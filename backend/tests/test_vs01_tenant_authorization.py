"""VS-01 — identity, tenant context and session authority, proved end to end.

The slice is `docs/plan/AMSDP_Numbered_Vertical_Slice_Task_List_V1.0.md` §6,
`VS-01`.  Its seven acceptance criteria are not all provable here; this module
proves the four that had **no test at all** before it was written, and states
the semantics of a fifth that the slice leaves unstated.

What this module pins
---------------------
* **Criterion 5 — expiry and revocation.** A token past its ``exp`` is refused
  with ``401`` on a route that accepts the *same principal and the same token
  claims* while the token is live.  Deactivating the account refuses the very
  next request on an already-issued token, and reactivating it revives that token
  — which is what "account state is the revocation lever" means, stated as a
  test rather than as a claim.
* **Criterion 3 — a forged tenant claim never widens scope.** A foreign
  organisation id in the path, repeated in the query string **and** in two
  plausible tenancy headers, is still a non-disclosing ``404`` — byte-identical
  to the body a nonexistent id produces.
* **Criterion 4 — no capability survives an organisation switch.** The only
  token-reissue route (``POST /api/v1/staff/session/branch``) refuses a branch
  from another organisation with the non-disclosing ``404`` and re-derives the
  token's ``org`` claim from the account row, so a client cannot name an
  organisation at all.  A *positive* switch control cannot exist yet: POB-16's
  per-organisation membership is VS-04's schema and does not exist
  (``V1-OPEN-3``), so the criterion is proved in the only direction the current
  model can express and the dependency is named rather than invented.
* **Criterion 7 — global tenant-username uniqueness.** Uniqueness is a
  server-side constraint, not a UI check: PostgreSQL refuses a duplicate username
  across two organisations, and two **concurrent** inserts of the same username
  commit exactly once.

What this module deliberately does **not** do
---------------------------------------------
It changes no behaviour.  It pins what exists.  Where what exists is weaker than
an acceptance criterion implies, the test asserts the **current** behaviour and
the gap is named rather than silently "fixed":

* **`V1-OPEN-1`** — **closed by `VS-04-FU-01`** (Product Owner decision
  `O-VS04FU01-1`, 2026-12-14).  This module originally pinned the opposite: the
  principal's *role* was taken from the token claim
  (``common/auth.py::get_current_user`` → ``role = payload["role"]``), so a role
  change did not take effect until the token expired, and that was named as the
  open item `V1-OPEN-1`.  The decision makes the token's ``role`` and ``branch``
  claims **advisory** and resolves the effective role from the database on every
  request (``common.role_resolution``), so a demotion takes effect on the very
  next call with an already-issued token.  The test below now pins the decided
  contract; it was renamed when the contract changed so the name cannot
  contradict the assertion.

Not covered here, and deliberately not duplicated
-------------------------------------------------
Denial-audit rows are `tests/test_denial_audit.py`; the matrix itself is
`tests/test_role_coverage.py`; platform/tenant matrix separation is
`tests/test_org_create_authority.py`; capability-grant delegation rules are
`identity/tests/test_capability_grants.py`.  Criterion 1's route inventory is a
document (`WPA-1`), not code.
"""

import json
import threading
import time
import uuid

import pytest
import sqlalchemy as sa
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from amsdp_test_support import (db_session, ensure_branch, ensure_org,
                                ensure_user, headers, load_app, purge_org, token,
                                uniq)
from common.database import SessionFactory
from common.denial_audit import DENIAL_ACTION
from common.models import AuditEvent, StaffUser

ORG = "vs01-alpha-org"
OTHER = "vs01-beta-org"
BRANCH = "vs01-alpha-branch"

#: username -> (role, organization, branch).  One user per property, so a test
#: that mutates a row cannot change the meaning of another test.
USERS = {
    "owner": ("org_admin", ORG, None),
    "status": ("org_admin", ORG, None),
    "role": ("org_admin", ORG, None),
    "rec": ("receptionist", ORG, BRANCH),
}

org_client = TestClient(load_app("organization"))
identity_client = TestClient(load_app("identity"))


@pytest.fixture(scope="module", autouse=True)
def seeded():
    """Create this module's tenants and principals once; purge them on exit."""
    ensure_org(ORG)
    ensure_org(OTHER)
    ensure_branch(BRANCH, ORG)
    names = {}
    for key, (role, org, branch) in USERS.items():
        username = f"vs01_{key}"
        ensure_user(username, role, org, branch)
        names[key] = username
    yield names
    purge_org(ORG)
    purge_org(OTHER)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _expired_token(username: str, *, seconds: int = 60) -> str:
    """The user's own token, re-signed with an ``exp`` already in the past.

    The claims are copied from a real token so the *only* difference from an
    accepted request is the expiry.  The signing key is the application's own
    (``common.auth._SECRET``): this test proves that our verifier rejects an
    expired token it could otherwise verify, which is the property that matters
    — a token signed by a stranger would be rejected for the wrong reason.
    """
    import jwt
    from common import auth as common_auth

    claims = jwt.decode(token(username), options={"verify_signature": False})
    claims["exp"] = int(time.time()) - seconds
    return jwt.encode(claims, common_auth._SECRET, algorithm=common_auth._ALGO)


def _set(username: str, **fields) -> None:
    with db_session() as s:
        row = s.query(StaffUser).filter(StaffUser.username == username).one()
        for name, value in fields.items():
            setattr(row, name, value)
        s.commit()


def _org_path(org_id: str) -> str:
    return f"/api/v1/orgs/{org_id}"


# ---------------------------------------------------------------------------
# Criterion 5 — expiry forces re-login (POB-24)
# ---------------------------------------------------------------------------

def test_an_expired_token_is_refused_where_a_live_token_is_accepted(seeded):
    """The same claims, past ``exp``, are a 401 — and a 200 a minute earlier.

    Both halves matter: without the control the 401 could be caused by anything
    (a missing grant, a wrong org id); with it, expiry is the only difference.
    """
    username = seeded["owner"]
    live = org_client.get(_org_path(ORG), headers=headers(username))
    assert live.status_code == 200, live.text

    expired = _expired_token(username)
    stale = org_client.get(_org_path(ORG),
                           headers={"Authorization": f"Bearer {expired}"})
    assert stale.status_code == 401, stale.text
    assert "expired" in stale.text.lower(), (
        "an expired token must be distinguishable from an invalid one in the "
        f"refusal so the client re-authenticates instead of retrying: {stale.text!r}")


def test_deactivating_the_account_refuses_the_next_request_and_is_reversible(seeded):
    """Account state is the revocation lever — and it acts on the **next** call.

    The token is minted while the account is active and never re-issued.  After
    deactivation the same token is refused; after reactivation it works again,
    which proves the refusal came from the account row re-read on every request
    (``get_current_user``), not from anything cached in the token.
    """
    username = seeded["status"]
    live = headers(username)
    assert org_client.get(_org_path(ORG), headers=live).status_code == 200

    _set(username, status="suspended")
    try:
        refused = org_client.get(_org_path(ORG), headers=live)
        assert refused.status_code == 403, refused.text
        assert "not active" in refused.text.lower(), refused.text
    finally:
        _set(username, status="active")

    revived = org_client.get(_org_path(ORG), headers=live)
    assert revived.status_code == 200, (
        "reactivation must restore the same token: the refusal is account state, "
        f"re-read per request — not token revocation: {revived.text}")


def test_a_role_change_takes_effect_on_the_next_request_without_reissue(seeded):
    """`V1-OPEN-1`, closed by `VS-04-FU-01` — the database decides, not the claim.

    The former assertion was the opposite: the token's ``role`` claim governed
    until expiry.  The Product Owner decided on 2026-12-14 (`O-VS04FU01-1`) that
    the role is resolved from the database on every request and the claim is
    advisory, so a demotion takes effect on the very next call with an
    already-issued token — and the role still written in that token grants
    nothing.  The staff record is restored afterwards and the same token works
    again: nothing was revoked, the row changed.
    """
    username = seeded["role"]
    previous = headers(username)
    assert org_client.get(_org_path(ORG), headers=previous).status_code == 200

    _set(username, role="receptionist")
    try:
        demoted = org_client.get(_org_path(ORG), headers=previous)
        assert demoted.status_code == 403, (
            "the role is read from the database per request: " + demoted.text)
        after_issue = org_client.get(_org_path(ORG), headers=headers(username))
        assert after_issue.status_code == 403, (
            "a freshly issued token carries the same demoted role: " + after_issue.text)
    finally:
        _set(username, role="org_admin")
    restored = org_client.get(_org_path(ORG), headers=previous)
    assert restored.status_code == 200, (
        "reactivation restores the same token: the row changed, not the token: "
        + restored.text)

# ---------------------------------------------------------------------------
# Criterion 3 — a forged tenant claim never widens scope
# ---------------------------------------------------------------------------

def test_a_foreign_organisation_is_a_non_disclosing_404_whatever_the_caller_sends(seeded):
    """Path, query string and two tenancy headers cannot widen the caller's scope.

    The body of the refusal is compared with the body for an id that does not
    exist at all: a difference would disclose which ids are real (`.clinerules`
    §3 — cross-tenant access fails closed with 404, never 403).
    """
    username = seeded["owner"]
    base = headers(username)
    missing = org_client.get(_org_path("vs01-no-such-org"), headers=base)
    assert missing.status_code == 404, missing.text

    foreign = org_client.get(_org_path(OTHER), headers=base)
    assert foreign.status_code == 404, (
        f"a foreign organisation must never be 403 (that discloses existence): {foreign.text}")
    assert foreign.json() == missing.json(), (
        "a foreign org and a nonexistent org must be indistinguishable: "
        f"{foreign.json()} != {missing.json()}")

    forged = org_client.get(
        f"{_org_path(OTHER)}?organization_id={OTHER}&org={OTHER}",
        headers={**base, "X-Organization-Id": OTHER, "X-Org": OTHER})
    assert forged.status_code == 404, forged.text
    assert forged.json() == missing.json(), (
        "no request-supplied tenant value may influence the answer: " + forged.text)


# ---------------------------------------------------------------------------
# Criterion 7 — global tenant-username uniqueness (POB-22)
# ---------------------------------------------------------------------------

def _unique_index_definitions(table: str) -> list[str]:
    with db_session() as s:
        rows = s.execute(sa.text("""
            SELECT pg_get_indexdef(i.indexrelid)
            FROM pg_index i
            JOIN pg_class t ON t.oid = i.indrelid
            WHERE t.relname = :table AND i.indisunique
        """), {"table": table}).scalars().all()
    return list(rows)


def test_username_uniqueness_is_a_server_side_constraint():
    """A UI check is not a boundary; the database must be the one that refuses."""
    definitions = _unique_index_definitions("staff_users")
    assert any("(username)" in definition for definition in definitions), (
        "staff_users.username must carry a UNIQUE constraint so two organisations "
        f"cannot hold the same tenant username; unique indexes found: {definitions}")


def test_two_organisations_cannot_hold_the_same_username():
    username = uniq("vs01_dup")
    ensure_user(username, "receptionist", ORG, BRANCH)
    with pytest.raises(IntegrityError):
        with db_session() as s:
            s.add(StaffUser(id=str(uuid.uuid4()), organization_id=OTHER,
                            username=username, password_hash="x",
                            display_name="Duplicate", role="receptionist",
                            status="active", locale="en"))
            s.commit()


def test_a_concurrent_insert_of_the_same_username_commits_exactly_once():
    """The constraint holds under concurrency, not only in sequence.

    Two threads insert the *same* username into two organisations and are
    released together; PostgreSQL lets exactly one commit and refuses the other.
    """
    username = uniq("vs01_race")
    barrier = threading.Barrier(2, timeout=20)
    outcomes: list[str] = []
    lock = threading.Lock()

    def attempt(organization_id: str) -> None:
        session = SessionFactory()
        outcome = "error"
        try:
            session.add(StaffUser(id=str(uuid.uuid4()),
                                  organization_id=organization_id,
                                  username=username, password_hash="x",
                                  display_name="Race", role="receptionist",
                                  status="active", locale="en"))
            barrier.wait()
            session.commit()
            outcome = "committed"
        except IntegrityError:
            session.rollback()
            outcome = "refused"
        except Exception:                              # noqa: BLE001 - reported
            session.rollback()
            outcome = "error"
        finally:
            session.close()
            with lock:
                outcomes.append(outcome)

    threads = [threading.Thread(target=attempt, args=(org,), daemon=True)
               for org in (ORG, OTHER)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    assert sorted(outcomes) == ["committed", "refused"], (
        "exactly one concurrent insert of a duplicate username may commit "
        f"(POB-22); outcomes were {outcomes}")


# ---------------------------------------------------------------------------
# Criterion 4 — no capability from organisation A survives a switch to B
# ---------------------------------------------------------------------------

def _claims(authorization: str) -> dict:
    """The verified claims of a returned token (the key is the application's)."""
    import jwt
    from common import auth as common_auth

    return jwt.decode(authorization, common_auth._SECRET,
                      algorithms=[common_auth._ALGO])


def test_the_session_cannot_be_reissued_into_another_organisation(seeded):
    """The one token-reissue route re-derives the organisation from the account.

    Criterion 4 asks that no capability from organisation A survive a switch to
    organisation B.  It is proved here as a **safety property of the only
    re-issue path that exists** (``POST /api/v1/staff/session/branch``, DR-WORK-03):

    * a branch belonging to another organisation is the non-disclosing ``404`` —
      ``permitted_branches`` is computed inside ``user.organization_id``, so the
      body can choose a *branch* only from the principal's own tenant;
    * the token the route returns takes ``org`` from the **account row**, so a
      client that puts ``organization_id`` in the body cannot influence it.  The
      repeated payload below is what makes that a test rather than a reading: the
      same request succeeds for the caller's own branch and still comes back with
      the caller's own organisation.

    A positive *switch organisation* control does **not** exist, and cannot yet:
    POB-16 requires per-organisation membership and assignments, and
    ``StaffUser`` carries a single ``organization_id`` with no membership table.
    That model is VS-04's scope, so VS-01 records the property as satisfied in the
    only direction the current schema can express and names the dependency instead
    of inventing a switch (``V1-OPEN-3``).
    """
    username = seeded["rec"]
    foreign_branch = ensure_branch("vs01-beta-branch", OTHER)

    refused = identity_client.post(
        "/api/v1/staff/session/branch",
        json={"branch_id": foreign_branch, "organization_id": OTHER},
        headers=headers(username))
    assert refused.status_code == 404, refused.text
    assert refused.json().get("detail") == "not found", (
        "a foreign branch must be indistinguishable from an unknown one: "
        f"{refused.text!r}")

    with db_session() as s:
        denials = s.query(AuditEvent).filter(
            AuditEvent.action == DENIAL_ACTION,
            AuditEvent.target_id == "POST /api/v1/staff/session/branch").all()
    assert denials, "a refused session re-issue must be recorded as a denial"

    accepted = identity_client.post(
        "/api/v1/staff/session/branch",
        json={"branch_id": BRANCH, "organization_id": OTHER},
        headers=headers(username))
    assert accepted.status_code == 200, accepted.text
    claims = _claims(accepted.json()["token"])
    assert claims["org"] == ORG, (
        "the organisation is the account's, never the request body's: "
        f"{claims['org']!r}")
    assert claims["branch"] == BRANCH, claims["branch"]
    assert OTHER not in json.dumps(accepted.json()), (
        "the refusal and the re-issue must not echo the foreign organisation")


def test_the_reissue_contract_has_no_organisation_field_at_all():
    """A client cannot *name* an organisation on the re-issue route.

    Stronger than trusting the handler: the published request body is checked, so
    a future field addition that made a tenant switch expressible would have to
    change this test as well as the schema.
    """
    spec = identity_client.app.openapi()
    body = spec["paths"]["/api/v1/staff/session/branch"]["post"]["requestBody"]
    ref = body["content"]["application/json"]["schema"]["$ref"].split("/")[-1]
    properties = spec["components"]["schemas"][ref]["properties"]
    assert "organization_id" not in properties, properties
    assert "branch_id" in properties, properties


