"""VS-04 — staff, invitations and effective-dated scoped roles with history.

Seven criteria (`VS-04` P7), each against the mechanism that makes it true:

1. A second active operational role is refused deterministically, **at constraint
   level and under concurrency**.
2. A scheduled assignment is inactive at *t−1s* and active at *t*.
3. History is append-only: the rows that existed before a change are unmodified
   after it, and the count only grows.
4. A branch-scoped administrator cannot read or write another branch — or another
   organisation — however the branch is named: `404` plus a recorded denial.  Since
   PO decision `POB-34` the *write* half is enforced by the capability gate being
   passed, so both halves are proved over HTTP with the branch coming from the
   token.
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
BB = "vs04-branch-b"

ADMIN = "vs04_org_admin"
BRANCH_ADMIN = "vs04_branch_admin"
COLLEAGUE_B2 = "vs04_colleague_b2"
FOREIGN_STAFF = "vs04_foreign_staff"

PASSWORD = "correct-horse-9"
DENIAL_SETTLE_SECONDS = 3.0
DENIAL_POLL_SECONDS = 0.02


@pytest.fixture(scope="module", autouse=True)
def world():
    ensure_org(ORG)
    ensure_org(ORG_B)
    ensure_branch(B1, ORG)
    ensure_branch(B2, ORG)
    ensure_branch(BB, ORG_B)
    ensure_user(ADMIN, "org_admin", ORG)
    ensure_user(BRANCH_ADMIN, "branch_admin", ORG, B1)
    ensure_user(COLLEAGUE_B2, "receptionist", ORG, B2)
    # A staff member of another tenant: the cross-organisation boundary is proved
    # against a real row, not only against a branch id that belongs to nobody.
    ensure_user(FOREIGN_STAFF, "receptionist", ORG_B, BB)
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
# Criterion 4 — a branch administrator is confined to its branch and its tenant
# ---------------------------------------------------------------------------

def test_a_branch_admin_cannot_read_another_branch_over_http():
    """The read half: `branch_admin` holds ``staff.read``, so this is live."""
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


def test_a_branch_admin_administers_staff_in_its_own_branch():
    """The write half over HTTP, with the branch coming from the token.

    Before PO decision `POB-34` (2026-12-14, `VS-04` `VT-OPEN-3`) `branch_admin`
    held ``staff.read`` only, so every write was answered ``403`` by the capability
    gate before scope was consulted and the confinement could be proved only at the
    rule.  The grant makes it the *reached* boundary, so it is proved here — at the
    layer that enforces it, through the routes a screen calls.
    """
    invitation = identity_client.post(
        "/api/v1/staff/invitations",
        json={"username": uniq("vs04_staff"), "display_name": "Own Branch",
              "role": "receptionist", "branch_id": B1},
        headers=headers(BRANCH_ADMIN))
    assert invitation.status_code == 202, invitation.text
    assert invitation.json()["branch_id"] == B1
    accepted = _accept(invitation.json()["invitation_token"])

    # Naming no branch falls back to the token's branch — never to the
    # organization, which a branch-confined caller could not administer.
    unnamed = identity_client.post(
        "/api/v1/staff/invitations",
        json={"username": uniq("vs04_staff"), "display_name": "Defaulted",
              "role": "receptionist"},
        headers=headers(BRANCH_ADMIN))
    assert unnamed.status_code == 202, unnamed.text
    assert unnamed.json()["branch_id"] == B1

    future = (datetime.now(timezone.utc) + timedelta(days=1)).replace(microsecond=0)
    scheduled = identity_client.post(
        f"/api/v1/staff/users/{accepted['user_id']}/role-assignments",
        json={"role": "assistant", "branch_id": B1,
              "effective_from": future.isoformat()},
        headers=headers(BRANCH_ADMIN))
    assert scheduled.status_code == 201, scheduled.text
    assert scheduled.json()["status"] == "scheduled"

    read = identity_client.get(
        f"/api/v1/staff/users/{accepted['user_id']}/role-assignments",
        headers=headers(BRANCH_ADMIN))
    assert read.status_code == 200, read.text
    assert read.json()["effective_role"] == "receptionist"

    renamed = identity_client.patch(
        f"/api/v1/staff/users/{accepted['user_id']}",
        json={"display_name": "Renamed By Branch Admin"},
        headers=headers(BRANCH_ADMIN))
    assert renamed.status_code == 200, renamed.text
    assert renamed.json()["display_name"] == "Renamed By Branch Admin"

    # Created through the staff route with no branch named, the person belongs to
    # the caller's branch rather than to the organization.
    username = uniq("vs04_staff")
    created = identity_client.post(
        "/api/v1/staff/users",
        json={"organization_id": ORG, "username": username, "password": PASSWORD,
              "display_name": "Created Here", "role": "receptionist"},
        headers=headers(BRANCH_ADMIN))
    assert created.status_code == 201, created.text
    with db_session() as s:
        assert s.query(StaffUser).filter(
            StaffUser.username == username).one().branch_id == B1


def test_a_branch_admin_cannot_touch_another_branch_however_it_is_named():
    """Every way of naming the other branch gets the same non-disclosing answer."""
    with db_session() as s:
        other_id = s.query(StaffUser.id).filter(
            StaffUser.username == COLLEAGUE_B2).scalar()
    inside = _new_staff("receptionist", branch_id=B1)
    previous = _denials()

    # 1. The other branch named in the payload of an invitation.
    invited = identity_client.post(
        "/api/v1/staff/invitations",
        json={"username": uniq("vs04_staff"), "display_name": "Elsewhere",
              "role": "receptionist", "branch_id": B2},
        headers=headers(BRANCH_ADMIN))
    assert invited.status_code == 404, invited.text
    assert invited.json()["detail"] == "not found"

    # 2. The other branch named in the payload of a role change.
    moved = identity_client.post(
        f"/api/v1/staff/users/{inside['user_id']}/role-assignments",
        json={"role": "assistant", "branch_id": B2,
              "effective_from": (datetime.now(timezone.utc)
                                 + timedelta(days=1)).isoformat()},
        headers=headers(BRANCH_ADMIN))
    assert moved.status_code == 404, moved.text

    # 3. A person who belongs to the other branch, with the *caller's* branch in
    #    the payload: the row decides, not the body.
    assignment = identity_client.post(
        f"/api/v1/staff/users/{other_id}/role-assignments",
        json={"role": "assistant", "branch_id": B1},
        headers=headers(BRANCH_ADMIN))
    assert assignment.status_code == 404, assignment.text

    # 4. The roster is the branch's, not the organization's.
    roster = identity_client.get("/api/v1/staff/users",
                                 headers=headers(BRANCH_ADMIN))
    assert roster.status_code == 200, roster.text
    rows = roster.json()
    assert other_id not in {row["id"] for row in rows}
    assert rows and all(row["branch_id"] == B1 for row in rows)

    # 5. Creating a person in the other branch.
    created = identity_client.post(
        "/api/v1/staff/users",
        json={"organization_id": ORG, "username": uniq("vs04_staff"),
              "password": PASSWORD, "display_name": "Wrong Branch",
              "role": "receptionist", "branch_id": B2},
        headers=headers(BRANCH_ADMIN))
    assert created.status_code == 404, created.text

    # 6. Editing them; and moving one of its own people out of the branch.
    edited = identity_client.patch(
        f"/api/v1/staff/users/{other_id}",
        json={"display_name": "Not Yours"},
        headers=headers(BRANCH_ADMIN))
    assert edited.status_code == 404, edited.text
    out = identity_client.patch(
        f"/api/v1/staff/users/{inside['user_id']}",
        json={"branch_id": B2},
        headers=headers(BRANCH_ADMIN))
    assert out.status_code == 404, out.text
    with db_session() as s:
        assert s.query(StaffUser).filter(
            StaffUser.id == inside["user_id"]).one().branch_id == B1, (
            "a refused move must not be half-applied")

    assert _wait_for_denial(previous) > previous


def test_an_org_admin_administers_staff_across_branches_of_its_organization():
    """The organization-wide half of the same rule (`POB-34`)."""
    invitation = identity_client.post(
        "/api/v1/staff/invitations",
        json={"username": uniq("vs04_staff"), "display_name": "Second Branch",
              "role": "receptionist", "branch_id": B2},
        headers=headers(ADMIN))
    assert invitation.status_code == 202, invitation.text
    assert invitation.json()["branch_id"] == B2
    accepted = _accept(invitation.json()["invitation_token"])

    future = (datetime.now(timezone.utc) + timedelta(days=1)).replace(microsecond=0)
    scheduled = identity_client.post(
        f"/api/v1/staff/users/{accepted['user_id']}/role-assignments",
        json={"role": "assistant", "branch_id": B2,
              "effective_from": future.isoformat()},
        headers=headers(ADMIN))
    assert scheduled.status_code == 201, scheduled.text
    assert scheduled.json()["branch_id"] == B2

    read = identity_client.get(
        f"/api/v1/staff/users/{accepted['user_id']}/role-assignments",
        headers=headers(ADMIN))
    assert read.status_code == 200, read.text

    renamed = identity_client.patch(
        f"/api/v1/staff/users/{accepted['user_id']}",
        json={"display_name": "Renamed Across Branches"},
        headers=headers(ADMIN))
    assert renamed.status_code == 200, renamed.text

    with db_session() as s:
        other_id = s.query(StaffUser.id).filter(
            StaffUser.username == COLLEAGUE_B2).scalar()
    listed = {row["id"] for row in identity_client.get(
        "/api/v1/staff/users", headers=headers(ADMIN)).json()}
    assert accepted["user_id"] in listed
    assert other_id in listed, "the org administrator is not branch-confined"


def test_neither_role_can_cross_the_organization_boundary():
    """`POB-34` §4: the tenant boundary holds for both roles, on every route."""
    with db_session() as s:
        foreign_id = s.query(StaffUser.id).filter(
            StaffUser.username == FOREIGN_STAFF).scalar()

    for actor in (ADMIN, BRANCH_ADMIN):
        # Another tenant's branch, named as the destination of an invitation.
        invited = identity_client.post(
            "/api/v1/staff/invitations",
            json={"username": uniq("vs04_staff"), "display_name": "Foreign",
                  "role": "receptionist", "branch_id": BB},
            headers=headers(actor))
        assert invited.status_code == 404, (actor, invited.text)

        # Another tenant's staff member: read, assign, edit.
        read = identity_client.get(
            f"/api/v1/staff/users/{foreign_id}/role-assignments",
            headers=headers(actor))
        assert read.status_code == 404, (actor, read.text)
        assigned = identity_client.post(
            f"/api/v1/staff/users/{foreign_id}/role-assignments",
            json={"role": "assistant", "branch_id": BB},
            headers=headers(actor))
        assert assigned.status_code == 404, (actor, assigned.text)
        edited = identity_client.patch(
            f"/api/v1/staff/users/{foreign_id}",
            json={"display_name": "Not Yours"},
            headers=headers(actor))
        assert edited.status_code == 404, (actor, edited.text)

        # Creating into another tenant's branch: the branch check refuses both,
        # and another tenant's organization is refused outright.
        created = identity_client.post(
            "/api/v1/staff/users",
            json={"organization_id": ORG, "username": uniq("vs04_staff"),
                  "password": PASSWORD, "display_name": "Foreign Branch",
                  "role": "receptionist", "branch_id": BB},
            headers=headers(actor))
        assert created.status_code == 404, (actor, created.text)
        other_org = identity_client.post(
            "/api/v1/staff/users",
            json={"organization_id": ORG_B, "username": uniq("vs04_staff"),
                  "password": PASSWORD, "display_name": "Other Tenant",
                  "role": "receptionist"},
            headers=headers(actor))
        assert other_org.status_code == 422, (actor, other_org.text)

        roster = identity_client.get("/api/v1/staff/users",
                                     headers=headers(actor))
        assert roster.status_code == 200, (actor, roster.text)
        assert {row["organization_id"] for row in roster.json()} == {ORG}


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
