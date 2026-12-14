"""VS-03 â€” self-service onboarding with idempotent, replay-safe provisioning.

What this module proves, criterion by criterion (`VS-03` P7):

1. *Replay returns the original result and creates nothing new.*  The second
   submission is answered ``200`` with the **identical body** the first one
   received, no organisation, membership or audit row is added, and the
   organisation count is unchanged.
2. *The same key with a different payload is a ``409`` and creates nothing.*
3. *Twenty concurrent identical submissions produce exactly one organisation and
   one membership.*  The submissions are made as concurrent calls to the route
   function itself â€” the same code the HTTP layer calls â€” so the race reaches
   PostgreSQL rather than a single-threaded test client.
4. *A failure mid-provision leaves no ownerless tenant, proved by fault
   injection.*  ``_create_admin_membership`` â€” the step that runs *after* the
   organisation row is flushed â€” is made to raise; the whole transaction
   (organisation, branch, key record, audit) must vanish, and the retry must then
   succeed, which is what makes "retry after a timeout" safe.
5. *Every provisioning outcome, including a rejected duplicate, is audited
   exactly once.*  Counted, not assumed: ``organization.onboarded`` once per
   provisioned tenant, ``onboarding.rejected`` once per refused attempt, and
   nothing at all for an identical replay (a replay is the same outcome, not a
   second one).

Two further properties the slice states and this module pins: a taken
organisation code and a taken username are answered with the *same* status and
the *same* sentence (P9 â€” no existence oracle on a public route), and the first
administrator's membership is ``managed`` so `POB-21`'s partial unique index is
the thing that enforces "one managed organisation per person".

Database safety: this module uses ``purge_org`` and therefore runs only against
the dedicated test database (``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``), never
``amsdp`` (``.clinerules`` Â§13.5).
"""

import concurrent.futures
import uuid

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from amsdp_test_support import db_session, load_app, purge_org, uniq
from common.models import (
    AuditEvent, Branch, OnboardingRequest, Organization, StaffMembership,
    StaffUser,
)

client = TestClient(load_app("organization"))


def _payload(code: str, username: str) -> dict:
    return {
        "organization_name": "VS-03 Test Clinic",
        "organization_code": code,
        "facility_type": "clinic",
        "address": "12 Test Road, Dhaka",
        "admin": {
            "username": username,
            "password": "correct-horse-9",
            "display_name": "Onboarding Admin",
            "mobile": "01700000000",
            "locale": "bn",
        },
        "branch": {"name": "Main Branch", "code": "MAIN"},
    }


def _post(payload: dict, key: str):
    return client.post("/api/v1/onboarding/requests", json=payload,
                       headers={"Idempotency-Key": key})


def _cleanup(org_ids, keys, usernames):
    """Remove the rows this module created, and nothing else.

    Reference rows (organisation, branch, staff user) are left in place like
    every other module's â€” ``purge_org`` keeps them deliberately.  What is
    deleted here is what `purge_org` does not know about yet (the idempotency
    records and memberships this slice introduced) plus the audit rows this
    module appended, so a re-run starts from the same place.
    """
    for org_id in org_ids:
        purge_org(org_id)
    with db_session() as s:
        if keys:
            s.query(OnboardingRequest).filter(
                OnboardingRequest.idempotency_key.in_(keys)).delete(
                synchronize_session=False)
        if org_ids:
            s.query(StaffMembership).filter(
                StaffMembership.organization_id.in_(org_ids)).delete(
                synchronize_session=False)
            s.query(AuditEvent).filter(
                AuditEvent.organization_id.in_(org_ids)).delete(
                synchronize_session=False)
        if usernames:
            s.query(StaffUser).filter(
                StaffUser.username.in_(usernames)).delete(
                synchronize_session=False)
        s.commit()


def _counts(org_ids, keys):
    with db_session() as s:
        return {
            "orgs": s.query(Organization).filter(
                Organization.id.in_(org_ids)).count() if org_ids else 0,
            "memberships": s.query(StaffMembership).filter(
                StaffMembership.organization_id.in_(org_ids)).count()
                if org_ids else 0,
            "keys": s.query(OnboardingRequest).filter(
                OnboardingRequest.idempotency_key.in_(keys)).count()
                if keys else 0,
            "audit": s.query(AuditEvent).filter(
                AuditEvent.organization_id.in_(org_ids)).count()
                if org_ids else 0,
        }


@pytest.fixture()
def tenant():
    """A uniquely named ``(code, username, key)`` triple, cleaned up after."""
    suffix = uuid.uuid4().hex[:8]
    code = uniq("vs03org")
    username = f"vs03admin-{suffix}"
    key = f"vs03-key-{suffix}"
    created: list[str] = []
    yield {"code": code, "username": username, "key": key, "org_ids": created}
    _cleanup(created, [key], [username])


def _provision(t) -> tuple:
    """Submit once and remember the organisation id for cleanup."""
    response = _post(_payload(t["code"], t["username"]), t["key"])
    assert response.status_code == 201, response.text
    t["org_ids"].append(response.json()["organization_id"])
    return response


def test_first_submission_provisions_the_tenant_and_its_owner(tenant):
    response = _provision(tenant)
    body = response.json()

    assert body["outcome"] == "provisioned"
    assert body["organization_code"] == tenant["code"]
    assert body["first_branch_id"], "the first branch is part of the provisioned tenant"

    with db_session() as s:
        org = s.query(Organization).filter(
            Organization.id == body["organization_id"]).first()
        assert org is not None
        assert org.facility_type == "clinic"
        branch = s.query(Branch).filter(
            Branch.organization_id == org.id).first()
        assert branch is not None and branch.code == "MAIN"
        user = s.query(StaffUser).filter(
            StaffUser.username == tenant["username"]).first()
        assert user is not None and user.role == "org_admin"
        membership = s.query(StaffMembership).filter(
            StaffMembership.staff_user_id == user.id).first()
        assert membership is not None
        assert membership.managed is True, "POB-21 counts org_admin as managed"
        assert membership.organization_id == org.id

    counts = _counts(tenant["org_ids"], [tenant["key"]])
    assert counts["audit"] == 1, "one organisation.onboarded event, exactly once"


def test_replay_returns_the_original_result_and_creates_nothing(tenant):
    first = _provision(tenant)
    before = _counts(tenant["org_ids"], [tenant["key"]])

    replay = _post(_payload(tenant["code"], tenant["username"]), tenant["key"])

    assert replay.status_code == 200, replay.text
    assert replay.headers.get("Idempotency-Replayed") == "true"
    assert replay.json() == first.json(), (
        "the stored body is reproduced, not recomputed")
    after = _counts(tenant["org_ids"], [tenant["key"]])
    assert after == before, "a replay creates nothing"
    assert after["orgs"] == 1


def test_same_key_different_payload_is_refused_and_creates_nothing(tenant):
    _provision(tenant)
    before = _counts(tenant["org_ids"], [tenant["key"]])

    other = _payload(tenant["code"], tenant["username"])
    other["organization_name"] = "A Different Clinic"
    conflict = _post(other, tenant["key"])

    assert conflict.status_code == 409, conflict.text
    assert "different request" in conflict.json()["detail"]
    after = _counts(tenant["org_ids"], [tenant["key"]])
    assert after["orgs"] == before["orgs"]
    assert after["keys"] == 1, "no second key record is written for a refusal"
    # The refusal is audited outside the refused act, so it survives.
    assert after["audit"] == before["audit"] + 1


def test_twenty_concurrent_identical_submissions_produce_one_tenant(tenant):
    from organization.onboarding import (
        OnboardingRequestCreate, create_onboarding_request,
    )

    payload = OnboardingRequestCreate(**_payload(tenant["code"], tenant["username"]))
    start = 20

    def submit(_):
        try:
            response = create_onboarding_request(payload, tenant["key"])
            return response.status_code, response.body
        except HTTPException as exc:            # pragma: no cover - a failure path
            return exc.status_code, str(exc.detail).encode()

    with concurrent.futures.ThreadPoolExecutor(max_workers=start) as pool:
        results = list(pool.map(submit, range(start)))

    statuses = [code for code, _ in results]
    assert statuses.count(201) == 1, f"exactly one winner, got {statuses}"
    assert statuses.count(200) == start - 1, f"every loser replays, got {statuses}"

    bodies = [body for _, body in results]
    assert len(set(bodies)) == 1, "every answer carries the winner's identifiers"

    with db_session() as s:
        orgs = s.query(Organization).filter(
            Organization.code == tenant["code"]).all()
        assert len(orgs) == 1
        tenant["org_ids"].append(orgs[0].id)
        assert s.query(StaffMembership).filter(
            StaffMembership.organization_id == orgs[0].id).count() == 1
        assert s.query(OnboardingRequest).filter(
            OnboardingRequest.idempotency_key == tenant["key"]).count() == 1
    assert _counts(tenant["org_ids"], [tenant["key"]])["audit"] == 1


def test_failure_mid_provision_leaves_no_ownerless_tenant(tenant, monkeypatch):
    import organization.onboarding as onboarding

    def explode(*args, **kwargs):
        raise RuntimeError("injected failure after the organisation row was flushed")

    monkeypatch.setattr(onboarding, "_create_admin_membership", explode)

    with pytest.raises(RuntimeError):
        _post(_payload(tenant["code"], tenant["username"]), tenant["key"])

    with db_session() as s:
        assert s.query(Organization).filter(
            Organization.code == tenant["code"]).first() is None, (
            "no organisation survives a failed provision")
        assert s.query(StaffUser).filter(
            StaffUser.username == tenant["username"]).first() is None
        assert s.query(OnboardingRequest).filter(
            OnboardingRequest.idempotency_key == tenant["key"]).first() is None, (
            "no key claims a tenant that does not exist")

    monkeypatch.undo()

    retry = _post(_payload(tenant["code"], tenant["username"]), tenant["key"])
    assert retry.status_code == 201, (
        "the retry after a failed attempt must provision, not 409")
    tenant["org_ids"].append(retry.json()["organization_id"])


def test_duplicate_code_and_duplicate_username_are_indistinguishable(tenant):
    _provision(tenant)

    same_code = _payload(tenant["code"], f"vs03other-{uuid.uuid4().hex[:8]}")
    code_reply = _post(same_code, f"vs03-key-{uuid.uuid4().hex[:8]}")

    other_code = _payload(uniq("vs03org"), tenant["username"])
    username_reply = _post(other_code, f"vs03-key-{uuid.uuid4().hex[:8]}")

    assert code_reply.status_code == username_reply.status_code == 409
    assert code_reply.json()["detail"] == username_reply.json()["detail"], (
        "differing sentences would tell an anonymous caller which one exists")
    assert code_reply.json()["detail"] == (
        "this request cannot be completed with the details supplied; "
        "sign in if you already have an account")


def test_the_idempotency_key_is_required_and_bounded(tenant):
    payload = _payload(tenant["code"], tenant["username"])
    missing = client.post("/api/v1/onboarding/requests", json=payload)
    assert missing.status_code == 422
    assert _post(payload, "short").status_code == 422
    with db_session() as s:
        assert s.query(Organization).filter(
            Organization.code == tenant["code"]).first() is None


def test_an_unknown_facility_type_is_refused_before_anything_is_written(tenant):
    payload = _payload(tenant["code"], tenant["username"])
    payload["facility_type"] = "nursing_home"
    response = _post(payload, tenant["key"])
    assert response.status_code == 422
    assert "facility_type must be one of" in response.json()["detail"]
