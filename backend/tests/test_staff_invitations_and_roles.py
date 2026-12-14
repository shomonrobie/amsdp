"""VS-04 — staff, invitations and effective-dated scoped roles with history.

Seven criteria (`VS-04` P7), each against the mechanism that makes it true:

1. A second active operational role is refused deterministically, **at constraint
   level and under concurrency**.
2. A scheduled assignment is inactive at *t−1s* and active at *t*.
3. History is append-only: the rows that existed before a change are unmodified
   after it, and the count only grows.
4. A branch-scoped administrator cannot read or write another branch: `404` plus a
   recorded denial.
5. A staff member with no mobile number can be created and can sign in.
6. Two staff hold the same role simultaneously without a false uniqueness error.
7. A person in two organisations is shown the active one and cannot act in the
   other by accident.

Database safety: uses ``purge_org`` and therefore runs only against the dedicated
test database (``AMSDP_TEST_MODE``/``_TARGET``/``_CONFIRM``), never ``amsdp``
(``.clinerules`` §13.5).
"""

import concurrent.futures
import time
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from amsdp_test_support import (db_session, ensure_branch, ensure_org,
                                ensure_user, headers, load_app, purge_org, uniq)
from common.denial_audit import DENIAL_ACTION
from common.models import (
    AuditEvent, StaffInvitation, StaffMembership, StaffRoleAssignment,
    StaffRoleAssignmentHistory, StaffUser,
)

identity_client = TestClient(load_app("identity"))
organization_client = TestClient(load_app("organization"))

ORG = "vs04-org"
ORG_B = "vs04-org-b"
B1 = "vs04-branch-1"
B2 = "vs04-branch-2"

ADMIN = "vs04_org_admin"
BRANCH_ADMIN = "vs04_branch_admin"
COLLEAGUE_B2 = "vs04_colleague_b2"

PASSWORD = "correct-horse-9"
DENIAL_SETTLE_SECONDS = 3.0
DENIAL_POLL_SECONDS = 0.02


@pytest.fixture(scope="module", autouse=True)
def world():
    ensure_org(ORG)
    ensure_org(ORG_B)
    ensure_branch(B1, ORG)
    ensure_branch(B2, ORG)
    ensure_user(ADMIN, "org_admin", ORG)
    ensure_user(BRANCH_ADMIN, "branch_admin", ORG, B1)
    ensure_user(COLLEAGUE_B2, "receptionist", ORG, B2)
    yield
    with db_session() as s:
        user_ids = [row[0] for row in s.query(StaffUser.id).filter(
            StaffUser.username.like("vs04_%")).all()]
        if user_ids:
            s.query(StaffRoleAssignmentHistory).filter(
                StaffRoleAssignmentHistory.staff_user_id.in_(user_ids)).delete(
                synchronize_session=False)
            s.query(StaffRoleAssignment).filter(
                StaffRoleAssignment.staff_user_id.in_(user_ids)).delete(
                synchronize_session=False)
            s.query(StaffMembership).filter(
                StaffMembership.staff_user_id.in_(user_ids)).delete(
                synchronize_session=False)
        s.query(StaffInvitation).filter(
            StaffInvitation.organization_id.in_([ORG, ORG_B])).delete(
            synchronize_session=False)
        s.commit()
    purge_org(ORG)


def _invite(role: str = "receptionist", branch_id: str = B1,
            mobile: str = None, as_user: str = ADMIN) -> dict:
    body = {
        "username": f"vs04_staff_{uuid.uuid4().hex[:8]}",
        "display_name": "VS-04 Staff",
        "role": role,
        "branch_id": branch_id,
        "locale": "bn",
    }
    if mobile is not None:
        body["mobile"] = mobile
    response = identity_client.post("/api/v1/staff/invitations", json=body,
                                    headers=headers(as_user))
    assert response.status_code == 202, response.text
    return response.json()


def _accept(token: str) -> dict:
    response = identity_client.post("/api/v1/staff/invitations/accept",
                                    json={"token": token, "password": PASSWORD})
    assert response.status_code == 201, response.text
    return response.json()


def _new_staff(role: str = "receptionist", branch_id: str = B1) -> dict:
    invitation = _invite(role=role, branch_id=branch_id)
    accepted = _accept(invitation["invitation_token"])
    accepted["username"] = invitation["username"]
    return accepted


def _history_rows(user_id: str) -> list:
    """Every history column, in a stable order — the append-only comparison."""
    with db_session() as s:
        rows = s.query(StaffRoleAssignmentHistory).filter(
            StaffRoleAssignmentHistory.staff_user_id == user_id,
        ).order_by(StaffRoleAssignmentHistory.recorded_at,
                   StaffRoleAssignmentHistory.id).all()
        return [
            (r.id, r.assignment_id, r.role, r.action, r.effective_from,
             r.effective_to, r.actor_id, r.reason)
            for r in rows
        ]


def _denials() -> int:
    with db_session() as s:
        return s.query(AuditEvent).filter(
            AuditEvent.action == DENIAL_ACTION,
            AuditEvent.organization_id == ORG).count()


def _branch_admin_auth(branch_id: str):
    """A branch-confined principal, built explicitly for the rule-level tests.

    Used only where the matrix has no role that both holds ``staff.manage`` and
    carries a branch, so the HTTP layer would answer 403 before scope is read.
    """
    from common.auth import AuthContext
    with db_session() as s:
        user = s.query(StaffUser).filter(
            StaffUser.username == BRANCH_ADMIN).one()
        return AuthContext(
            user_id=user.id, organization_id=ORG, branch_id=branch_id,
            role="branch_admin", username=BRANCH_ADMIN, locale="en",
            status="active", token_payload={})


def _wait_for_denial(previous: int) -> int:
    deadline = time.time() + DENIAL_SETTLE_SECONDS
    count = _denials()
    while count <= previous and time.time() < deadline:
        time.sleep(DENIAL_POLL_SECONDS)
        count = _denials()
    return count


# ---------------------------------------------------------------------------
# 1 — the invitation reports the channel honestly
# ---------------------------------------------------------------------------

def test_an_invitation_reports_the_channel_as_unavailable_and_stores_only_a_hash():
    body = _invite(mobile=None)

    assert body["delivery"] == "channel_unavailable"
    assert "no messaging channel is configured" in body["detail"]
    assert len(body["invitation_token"]) >= 20

    with db_session() as s:
        invitation = s.query(StaffInvitation).filter(
            StaffInvitation.id == body["invitation_id"]).one()
        assert invitation.status == "pending"
        assert invitation.mobile is None, "POB-23: contact is optional"
        assert invitation.token_hash != body["invitation_token"]
        assert len(invitation.token_hash) == 64, "only a SHA-256 is stored"
        events = s.query(AuditEvent).filter(
            AuditEvent.action == "staff.invited",
            AuditEvent.target_id == invitation.id).count()
        assert events == 1, "one invitation, one audit event"


def test_accepting_an_invitation_creates_the_person_membership_and_first_role():
    staff = _new_staff("receptionist")

    with db_session() as s:
        user = s.query(StaffUser).filter(StaffUser.id == staff["user_id"]).one()
        assert user.role == "receptionist"
        assert user.branch_id == B1
        assert user.mobile is None
        membership = s.query(StaffMembership).filter(
            StaffMembership.staff_user_id == user.id).one()
        assert membership.managed is False, "a receptionist is not a managed role"
        assignment = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == user.id).one()
        assert assignment.status == "active"
        assert assignment.occupies_slot is True

    actions = [row[3] for row in _history_rows(staff["user_id"])]
    assert actions == ["created", "activated"]


def test_a_token_cannot_be_redeemed_twice():
    invitation = _invite()
    _accept(invitation["invitation_token"])

    again = identity_client.post(
        "/api/v1/staff/invitations/accept",
        json={"token": invitation["invitation_token"], "password": PASSWORD})

    assert again.status_code == 409
    with db_session() as s:
        assert s.query(StaffUser).filter(
            StaffUser.username == invitation["username"]).count() == 1


def test_an_unknown_token_is_a_non_disclosing_404():
    response = identity_client.post(
        "/api/v1/staff/invitations/accept",
        json={"token": "not-a-real-token", "password": PASSWORD})
    assert response.status_code == 404
    assert response.json()["detail"] == "not found"


# ---------------------------------------------------------------------------
# Criteria 1 and 6 — the one-slot rule, and the role it must not over-fire on
# ---------------------------------------------------------------------------

def test_two_staff_hold_the_same_role_simultaneously():
    first = _new_staff("receptionist")
    second = _new_staff("receptionist")

    with db_session() as s:
        holders = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id.in_(
                [first["user_id"], second["user_id"]]),
            StaffRoleAssignment.occupies_slot.is_(True)).count()
        assert holders == 2, "the rule is per person, not per role"


def test_a_second_active_operational_role_is_refused():
    staff = _new_staff("receptionist")

    response = identity_client.post(
        f"/api/v1/staff/users/{staff['user_id']}/role-assignments",
        json={"role": "assistant", "branch_id": B1},
        headers=headers(ADMIN))

    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]
    with db_session() as s:
        assert s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"],
            StaffRoleAssignment.occupies_slot.is_(True)).count() == 1


def test_the_partial_unique_index_itself_refuses_a_second_slot_holder():
    staff = _new_staff("receptionist")

    with db_session() as s:
        s.add(StaffRoleAssignment(
            id=str(uuid.uuid4()),
            staff_user_id=staff["user_id"],
            organization_id=ORG,
            branch_id=B1,
            role="assistant",
            effective_from=datetime.now(timezone.utc),
            status="active",
            occupies_slot=True,
        ))
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()


def test_two_concurrent_immediate_assignments_admit_exactly_one():
    """The race the index, not the pre-check, has to win."""
    from common.auth import AuthContext
    from identity.staff_admin import AssignmentCreate, create_role_assignment

    username = uniq("vs04_staff")
    user_id = ensure_user(username, "receptionist", ORG, B1)
    with db_session() as s:
        admin = s.query(StaffUser).filter(
            StaffUser.username == ADMIN).one()
        auth = AuthContext(
            user_id=admin.id, organization_id=ORG, branch_id=None,
            role="org_admin", username=ADMIN, locale="en", status="active",
            token_payload={})

    def attempt(role):
        try:
            row = create_role_assignment(
                user_id, AssignmentCreate(role=role, branch_id=B1), auth)
            return 201, row["id"]
        except Exception as error:                      # noqa: BLE001 - reported
            status = getattr(error, "status_code", 500)
            return status, str(getattr(error, "detail", error))

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, ["receptionist", "assistant"]))

    statuses = [code for code, _ in results]
    assert statuses.count(201) == 1, f"exactly one winner, got {results}"
    assert statuses.count(409) == 1, f"the loser is refused, got {results}"
    with db_session() as s:
        assert s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == user_id,
            StaffRoleAssignment.occupies_slot.is_(True)).count() == 1


# ---------------------------------------------------------------------------
# Criterion 2 — a change never activates early
# ---------------------------------------------------------------------------

def test_a_scheduled_change_is_inactive_at_t_minus_one_second_and_active_at_t():
    from identity.staff_admin import settle_assignments

    staff = _new_staff("receptionist")
    moment = (datetime.now(timezone.utc) + timedelta(seconds=90)).replace(
        microsecond=0)

    response = identity_client.post(
        f"/api/v1/staff/users/{staff['user_id']}/role-assignments",
        json={"role": "assistant", "branch_id": B1,
              "effective_from": moment.isoformat(),
              "reason": "promotion"},
        headers=headers(ADMIN))
    assert response.status_code == 201, response.text
    assert response.json()["status"] == "scheduled", (
        "a future change must not be recorded as active")

    with db_session() as s:
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().role == "receptionist", (
            "POB-10: the personal role must not move before the instant")

    with db_session() as s:
        assert settle_assignments(
            s, organization_id=ORG, staff_user_id=staff["user_id"],
            now=moment - timedelta(seconds=1)) == 0
    with db_session() as s:
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().role == "receptionist"
        scheduled = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"],
            StaffRoleAssignment.role == "assistant").one()
        assert scheduled.status == "scheduled"
        assert scheduled.occupies_slot is False

    with db_session() as s:
        assert settle_assignments(
            s, organization_id=ORG, staff_user_id=staff["user_id"],
            now=moment) == 1
    with db_session() as s:
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().role == "assistant"
        rows = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"]).all()
        assert len(rows) == 2
        ended = [r for r in rows if r.role == "receptionist"][0]
        active = [r for r in rows if r.role == "assistant"][0]
        assert ended.status == "ended"
        assert ended.effective_to == moment
        assert ended.superseded_by == active.id
        assert active.status == "active"
        assert active.occupies_slot is True

    # The read agrees with the settled state, and states which role is effective.
    reported = identity_client.get(
        f"/api/v1/staff/users/{staff['user_id']}/role-assignments",
        headers=headers(ADMIN)).json()
    assert reported["effective_role"] == "assistant"
    assert [row["status"] for row in reported["assignments"]] == ["ended", "active"]


# ---------------------------------------------------------------------------
# Criterion 3 — history is append-only
# ---------------------------------------------------------------------------

def test_history_rows_are_unmodified_by_a_later_change():
    from identity.staff_admin import settle_assignments

    staff = _new_staff("receptionist")
    before = _history_rows(staff["user_id"])
    assert len(before) == 2, "created + activated for the first role"

    moment = (datetime.now(timezone.utc) + timedelta(seconds=60)).replace(
        microsecond=0)
    scheduled = identity_client.post(
        f"/api/v1/staff/users/{staff['user_id']}/role-assignments",
        json={"role": "assistant", "branch_id": B1,
              "effective_from": moment.isoformat()},
        headers=headers(ADMIN))
    assert scheduled.status_code == 201

    with db_session() as s:
        settle_assignments(s, organization_id=ORG,
                           staff_user_id=staff["user_id"], now=moment)

    after = _history_rows(staff["user_id"])
    assert len(after) == len(before) + 3, (
        "one 'created' for the new role, then 'ended' + 'activated'")
    assert after[:len(before)] == before, (
        "the rows that existed before the change must be byte-identical")

    with db_session() as s:
        rows = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"]).all()
        assert len(rows) == 2, "a change creates a row; it never deletes one"


# ---------------------------------------------------------------------------
# Criterion 4 — a branch administrator is confined to its branch
# ---------------------------------------------------------------------------

def test_a_branch_admin_cannot_read_another_branch_over_http():
    """The live half: `branch_admin` holds ``staff.read``, so this is reachable."""
    with db_session() as s:
        other_id = s.query(StaffUser.id).filter(
            StaffUser.username == COLLEAGUE_B2).scalar()

    previous = _denials()
    read = identity_client.get(
        f"/api/v1/staff/users/{other_id}/role-assignments",
        headers=headers(BRANCH_ADMIN))

    assert read.status_code == 404, read.text
    assert read.json()["detail"] == "not found", (
        "a colleague in another branch gets the same answer as an unknown id")
    assert _wait_for_denial(previous) > previous, (
        "a denial must be recorded, never swallowed")


def test_the_scope_rule_confines_a_staff_manager_to_its_own_branch():
    """The write half, proved at the rule rather than at the capability.

    `branch_admin` does **not** hold ``staff.manage`` today (it holds
    ``staff.read``: `POB-32` withheld the write), so an HTTP request from a branch
    administrator is refused ``403`` by the capability gate **before** scope is
    consulted.  That means the branch confinement of the *write* is, at present,
    defence in depth — exactly like `VS-02`'s branch-write check — and the way to
    prove the rule is to call the route with a principal that holds the capability
    and carries a branch, which is what this test does.  Whether a branch
    administrator should administer its own branch's staff is a Product Owner
    permissions decision, recorded as `VT-OPEN-3` in the completion report.
    """
    from identity.staff_admin import (
        AssignmentCreate, InvitationCreate, create_invitation,
        create_role_assignment,
    )

    auth = _branch_admin_auth(B1)
    with db_session() as s:
        other_id = s.query(StaffUser.id).filter(
            StaffUser.username == COLLEAGUE_B2).scalar()

    with pytest.raises(HTTPException) as assignment:
        create_role_assignment(
            other_id, AssignmentCreate(role="receptionist", branch_id=B1), auth)
    assert assignment.value.status_code == 404

    with pytest.raises(HTTPException) as invitation:
        create_invitation(
            InvitationCreate(username=uniq("vs04_staff"), display_name="Elsewhere",
                             role="receptionist", branch_id=B2), auth)
    assert invitation.value.status_code == 404

    # The same principal *may* schedule a change for staff inside its own branch.
    inside = _new_staff("receptionist", branch_id=B1)
    future = (datetime.now(timezone.utc) + timedelta(days=1)).replace(
        microsecond=0)
    allowed = create_role_assignment(
        inside["user_id"],
        AssignmentCreate(role="assistant", branch_id=B1, effective_from=future),
        _branch_admin_auth(B1))
    assert allowed["status"] == "scheduled"


def test_a_capability_without_a_scope_does_not_reach_the_route():
    refused = identity_client.post(
        "/api/v1/staff/invitations",
        json={"username": uniq("vs04_staff"), "display_name": "Peer",
              "role": "receptionist", "branch_id": B1},
        headers=headers(BRANCH_ADMIN))
    assert refused.status_code == 403, (
        "branch_admin holds staff.read only, so the capability gate answers first")


# ---------------------------------------------------------------------------
# Criterion 5 — contact verification is optional, not a gate on existence
# ---------------------------------------------------------------------------

def test_a_staff_member_without_a_mobile_number_can_be_created_and_sign_in():
    staff = _new_staff("receptionist")

    with db_session() as s:
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().mobile is None

    login = identity_client.post("/api/v1/staff/login",
                                 json={"username": staff["username"],
                                       "password": PASSWORD})
    assert login.status_code == 200, login.text
    assert login.json()["token"], "an account with no phone still operates"
    assert login.json()["user"]["role"] == "receptionist"


# ---------------------------------------------------------------------------
# Criterion 7 — two organisations, one active at a time
# ---------------------------------------------------------------------------

def test_a_person_in_two_organisations_is_shown_the_active_one():
    staff = _new_staff("receptionist")
    with db_session() as s:
        s.add(StaffMembership(
            id=str(uuid.uuid4()),
            staff_user_id=staff["user_id"],
            organization_id=ORG_B,
            role="receptionist",
            managed=False,
            status="active",
        ))
        s.commit()

    context = identity_client.get("/api/v1/staff/me/context",
                                  headers=headers(staff["username"]))
    assert context.status_code == 200, context.text
    body = context.json()
    assert body["active_organization_id"] == ORG
    assert [row["organization_id"] for row in body["other_memberships"]] == [ORG_B]
    assert "active organisation only" in body["note"]

    # The token acts in its own organisation, and nowhere else.
    foreign = organization_client.get(f"/api/v1/orgs/{ORG_B}/branches",
                                      headers=headers(staff["username"]))
    assert foreign.status_code == 404, (
        "a second membership must not become a second authority by accident")
