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
                                ensure_user, headers, load_app, purge_org, token,
                                uniq)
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


def _schedule(staff_user_id: str, *, role: str = "assistant",
              branch_id: str = B1, when: datetime = None,
              actor: str = ADMIN) -> dict:
    """Schedule a future role change through the route (201, status scheduled)."""
    moment = when or (datetime.now(timezone.utc)
                      + timedelta(days=1)).replace(microsecond=0)
    response = identity_client.post(
        f"/api/v1/staff/users/{staff_user_id}/role-assignments",
        json={"role": role, "branch_id": branch_id,
              "effective_from": moment.isoformat(),
              "reason": "scheduled change"},
        headers=headers(actor))
    assert response.status_code == 201, response.text
    assert response.json()["status"] == "scheduled", response.text
    return response.json()


def _make_due(assignment_id: str) -> None:
    """Make a scheduled row's instant *now* **without** settling it.

    This is the state a real deployment is in for the seconds between a
    scheduled instant passing and the sweep's next pass.  The instant must be
    later than the tenure it supersedes (the current holder's ``effective_from``
    was recorded moments before) and not in the future — ``now`` is both, and
    the row keeps ``status = 'scheduled'``, which is the input the resolver's
    ``effective_from <= now`` rule and ``settle_assignments`` both read.
    """
    with db_session() as s:
        row = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == assignment_id).one()
        row.effective_from = datetime.now(timezone.utc)
        s.commit()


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

def test_a_scheduled_change_is_inactive_at_t_minus_one_second_and_active_at_t(monkeypatch):
    """Criterion 2 — never early, in the record and at the boundary.

    One controlled instant: ``common.role_resolution.now_utc`` is the clock the
    resolver reads and ``identity.staff_admin._now`` delegates to it, so the
    settlement at *t−1s* / *t* and the effective-role read at the same instant
    cannot disagree because two clocks were consulted (Product Owner correction
    `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`).  The published assertions are
    unchanged; the boundary read is added beside them.
    """
    from common import role_resolution
    from identity.staff_admin import settle_assignments

    staff = _new_staff("receptionist")
    moment = (datetime.now(timezone.utc) + timedelta(seconds=90)).replace(
        microsecond=0)
    before = moment - timedelta(seconds=1)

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

    monkeypatch.setattr(role_resolution, "now_utc", lambda: before)
    with db_session() as s:
        assert settle_assignments(
            s, organization_id=ORG, staff_user_id=staff["user_id"],
            now=before) == 0
    with db_session() as s:
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().role == "receptionist"
        scheduled = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"],
            StaffRoleAssignment.role == "assistant").one()
        assert scheduled.status == "scheduled"
        assert scheduled.occupies_slot is False

    # The resolver agrees at t−1s: the predecessor still governs, and the read
    # that reports it settles nothing either.
    early = identity_client.get(
        f"/api/v1/staff/users/{staff['user_id']}/role-assignments",
        headers=headers(ADMIN))
    assert early.status_code == 200, early.text
    assert early.json()["effective_role"] == "receptionist", (
        "never early: at t−1s the predecessor role is still the effective one")
    assert [row["status"] for row in early.json()["assignments"]] == [
        "active", "scheduled"]

    monkeypatch.setattr(role_resolution, "now_utc", lambda: moment)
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


def test_a_future_dated_active_row_does_not_apply_and_the_predecessor_stands(monkeypatch):
    """PO correction — the instant gates an ``active`` row as well.

    The row below is ``active`` with its ``effective_from`` still ahead — the
    state a settlement driven with a supplied future instant, or any bad write,
    would leave behind.  It must decide nothing until that instant: the
    predecessor keeps governing, and at the exact instant the successor does.
    """
    from common import role_resolution
    from common.role_resolution import (SOURCE_ASSIGNMENT,
                                        resolve_effective_role)

    staff = _new_staff("receptionist")
    bearer = {"Authorization": f"Bearer {token(staff['username'])}"}
    instant = (datetime.now(timezone.utc) + timedelta(minutes=30)).replace(
        microsecond=0)
    before = instant - timedelta(seconds=1)
    with db_session() as s:
        s.add(StaffRoleAssignment(
            id=str(uuid.uuid4()), staff_user_id=staff["user_id"],
            organization_id=ORG, branch_id=B1, scope_type="branch",
            role="assistant", effective_from=instant, status="active",
            occupies_slot=False, created_by="test"))
        s.commit()

    with db_session() as s:
        assert resolve_effective_role(
            s, staff_user_id=staff["user_id"], organization_id=ORG,
            fallback_role="receptionist", fallback_branch_id=B1,
            now=before) == ("receptionist", B1, SOURCE_ASSIGNMENT), (
            "an active row whose instant has not arrived must not decide")
        assert resolve_effective_role(
            s, staff_user_id=staff["user_id"], organization_id=ORG,
            fallback_role="receptionist", fallback_branch_id=B1,
            now=instant) == ("assistant", B1, SOURCE_ASSIGNMENT), (
            "at the exact effective instant the successor applies")

    # The authorisation boundary, at the same two instants: the predecessor role
    # is not prematurely replaced, and the successor is in force exactly at t.
    monkeypatch.setattr(role_resolution, "now_utc", lambda: before)
    still = identity_client.get("/api/v1/staff/me/context", headers=bearer)
    assert still.status_code == 200, still.text
    assert still.json()["active_role"] == "receptionist", (
        "the predecessor is not replaced before the successor's instant")

    monkeypatch.setattr(role_resolution, "now_utc", lambda: instant)
    at_instant = identity_client.get("/api/v1/staff/me/context", headers=bearer)
    assert at_instant.status_code == 200, at_instant.text
    assert at_instant.json()["active_role"] == "assistant", (
        "at the exact effective instant the successor role applies")

    with db_session() as s:
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().role == "receptionist", (
            "resolution reads the rows; it does not rewrite the staff record")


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


# ---------------------------------------------------------------------------
# VS-04-FU-01 — the effective role at the authorisation boundary
# ---------------------------------------------------------------------------

def test_a_scheduled_change_is_effective_for_an_existing_token_at_t(monkeypatch):
    """Criterion 1 at the auth boundary: the token is not the authority.

    The token is minted *before* the change and is never re-issued.  Before the
    instant the session reports the old role; once the instant has arrived — and
    with no sweep having run and ``staff_users.role`` untouched — the same token
    reports the new one.  Both reads are taken on one controlled instant
    (`common.role_resolution.now_utc`), not on the wall clock racing the row's
    ``effective_from`` (`AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`).
    """
    from common import role_resolution

    staff = _new_staff("receptionist")
    old_token = token(staff["username"])
    old_headers = {"Authorization": f"Bearer {old_token}"}
    moment = (datetime.now(timezone.utc) + timedelta(seconds=120)).replace(
        microsecond=0)
    row = _schedule(staff["user_id"], role="assistant", when=moment)

    monkeypatch.setattr(role_resolution, "now_utc",
                        lambda: moment - timedelta(seconds=1))
    before = identity_client.get("/api/v1/staff/me/context", headers=old_headers)
    assert before.status_code == 200, before.text
    assert before.json()["active_role"] == "receptionist", (
        "POB-10: before the instant the change is not in force")

    monkeypatch.setattr(role_resolution, "now_utc", lambda: moment)
    after = identity_client.get("/api/v1/staff/me/context", headers=old_headers)
    assert after.status_code == 200, after.text
    assert after.json()["active_role"] == "assistant", (
        "a due assignment is the truth from its instant, for a token already issued")

    with db_session() as s:
        stored = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == row["id"]).one()
        assert stored.status == "scheduled" and stored.occupies_slot is False, (
            "the sweep has not run: the resolver read the row, it did not settle it")
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().role == "receptionist", (
            "the sweep has not run and the staff record has not moved")


def test_a_due_unsettled_scheduled_row_applies_at_its_instant_without_the_sweep(monkeypatch):
    """A due-but-unsettled ``scheduled`` row decides from its instant.

    One controlled instant: at *t−1s* the predecessor governs; at exactly *t*
    the successor does, with the row still ``scheduled`` and the staff record
    untouched — no sweep and no read-route settlement in between.
    """
    from common import role_resolution

    staff = _new_staff("receptionist")
    bearer = {"Authorization": f"Bearer {token(staff['username'])}"}
    instant = (datetime.now(timezone.utc) + timedelta(minutes=2)).replace(
        microsecond=0)
    _schedule(staff["user_id"], role="assistant", when=instant)

    monkeypatch.setattr(role_resolution, "now_utc",
                        lambda: instant - timedelta(seconds=1))
    before = identity_client.get("/api/v1/staff/me/context", headers=bearer)
    assert before.status_code == 200, before.text
    assert before.json()["active_role"] == "receptionist", (
        "the predecessor is not replaced before the instant")

    monkeypatch.setattr(role_resolution, "now_utc", lambda: instant)
    at_instant = identity_client.get("/api/v1/staff/me/context", headers=bearer)
    assert at_instant.status_code == 200, at_instant.text
    assert at_instant.json()["active_role"] == "assistant", (
        "a due-but-unsettled row is the truth from its instant")

    with db_session() as s:
        stored = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"],
            StaffRoleAssignment.role == "assistant").one()
        assert stored.status == "scheduled" and stored.occupies_slot is False, (
            "the resolver read the row; it did not settle it")
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().role == "receptionist", (
            "the staff record does not move until settlement runs")


def test_the_effective_role_falls_back_when_no_assignment_exists():
    """A principal with no dated rows is unaffected: the staff record answers."""
    from common.role_resolution import (SOURCE_STAFF_RECORD,
                                        resolve_effective_role)

    username = uniq("vs04_staff")
    user_id = ensure_user(username, "receptionist", ORG, B1)
    with db_session() as s:
        assert s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == user_id).count() == 0, (
            "this fixture must have no assignment history at all")
        user = s.query(StaffUser).filter(StaffUser.id == user_id).one()
        role, branch, source = resolve_effective_role(
            s, staff_user_id=user.id, organization_id=ORG,
            fallback_role=user.role, fallback_branch_id=user.branch_id)
    assert (role, branch, source) == ("receptionist", B1, SOURCE_STAFF_RECORD)

    context = identity_client.get("/api/v1/staff/me/context",
                                  headers=headers(username))
    assert context.status_code == 200, context.text
    assert context.json()["active_role"] == "receptionist"


def test_an_ended_tenure_does_not_fall_back_to_the_stale_role():
    """History exists and no interval applies → fail closed, never the staff row."""
    from common.role_resolution import RoleResolutionError, resolve_effective_role

    staff = _new_staff("receptionist")
    with db_session() as s:
        row = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"]).one()
        row.status = "ended"
        row.effective_to = datetime.now(timezone.utc)
        row.occupies_slot = False
        s.commit()
    with db_session() as s:
        user = s.query(StaffUser).filter(StaffUser.id == staff["user_id"]).one()
        assert user.role == "receptionist", "the stale projection still says so"
        with pytest.raises(RoleResolutionError):
            resolve_effective_role(
                s, staff_user_id=user.id, organization_id=ORG,
                fallback_role=user.role, fallback_branch_id=user.branch_id)

    refused = identity_client.get("/api/v1/staff/me/context",
                                  headers=headers(staff["username"]))
    assert refused.status_code == 403, refused.text
    assert refused.json()["detail"] == "role could not be resolved"


def test_the_effective_role_is_scoped_to_the_token_organization():
    """Rows of the same person in another tenant are never read (`.clinerules` §3)."""
    from common.role_resolution import (SOURCE_ASSIGNMENT,
                                        resolve_effective_role)

    staff = _new_staff("receptionist")
    with db_session() as s:
        s.add(StaffRoleAssignment(
            id=str(uuid.uuid4()), staff_user_id=staff["user_id"],
            organization_id=ORG_B, branch_id=BB, scope_type="branch",
            role="branch_admin",
            effective_from=datetime.now(timezone.utc) - timedelta(days=1),
            status="active", occupies_slot=True, created_by="test"))
        s.commit()
    with db_session() as s:
        user = s.query(StaffUser).filter(StaffUser.id == staff["user_id"]).one()
        role, _branch, source = resolve_effective_role(
            s, staff_user_id=user.id, organization_id=ORG,
            fallback_role=user.role, fallback_branch_id=user.branch_id)
        assert role == "receptionist" and source == SOURCE_ASSIGNMENT
        other, _branch_b, _source_b = resolve_effective_role(
            s, staff_user_id=user.id, organization_id=ORG_B,
            fallback_role=user.role, fallback_branch_id=user.branch_id)
        assert other == "branch_admin", "the other tenant's row answers only there"
    context = identity_client.get("/api/v1/staff/me/context",
                                  headers=headers(staff["username"]))
    assert context.status_code == 200, context.text
    assert context.json()["active_role"] == "receptionist"


def test_both_auth_dependencies_resolve_the_same_effective_role():
    """`get_current_user` and `get_optional_user` cannot drift apart."""
    from fastapi.security import HTTPAuthorizationCredentials
    from common.auth import get_current_user, get_optional_user

    staff = _new_staff("receptionist")
    token_value = token(staff["username"])
    row = _schedule(staff["user_id"], role="assistant")
    _make_due(row["id"])

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials=token_value)
    required = get_current_user(credentials)
    optional = get_optional_user(credentials)
    assert required.role == optional.role == "assistant"
    assert required.branch_id == optional.branch_id == B1
    assert required.token_payload.get("role") == "receptionist", (
        "the claim is advisory; the dated row decided for both dependencies")


def test_the_role_assignment_read_reports_the_resolved_effective_role():
    """`O-VS04FU01-5`: `effective_role` is the resolver's answer, not `user.role`."""
    from common.role_resolution import (SOURCE_ASSIGNMENT,
                                        resolve_effective_role)

    staff = _new_staff("receptionist")
    row = _schedule(staff["user_id"], role="assistant")
    _make_due(row["id"])                      # due, not yet settled
    with db_session() as s:
        role, branch, source = resolve_effective_role(
            s, staff_user_id=staff["user_id"], organization_id=ORG,
            fallback_role="receptionist", fallback_branch_id=B1)
        assert (role, branch, source) == ("assistant", B1, SOURCE_ASSIGNMENT), (
            "a due row decides from its instant, before the sweep")

    reported = identity_client.get(
        f"/api/v1/staff/users/{staff['user_id']}/role-assignments",
        headers=headers(ADMIN)).json()
    assert reported["effective_role"] == "assistant"
    assert reported["effective_branch_id"] == B1
    statuses = {item["id"]: item["status"] for item in reported["assignments"]}
    assert statuses[row["id"]] == "active", "the read settles the row it reports"


# ---------------------------------------------------------------------------
# VS-04-FU-01 — the settlement sweep
# ---------------------------------------------------------------------------

def test_the_settlement_sweep_activates_only_due_rows_and_is_idempotent():
    """Criterion 2: recorded without a screen, never early, never twice."""
    from identity.staff_admin import settle_due_assignments

    due_staff = _new_staff("receptionist")
    later_staff = _new_staff("receptionist")
    due_row = _schedule(due_staff["user_id"], role="assistant")
    later_row = _schedule(later_staff["user_id"], role="assistant")
    _make_due(due_row["id"])

    first = settle_due_assignments()
    assert first["failures"] == 0, first
    assert first["activated"] >= 1, first

    with db_session() as s:
        due = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == due_row["id"]).one()
        assert due.status == "active" and due.occupies_slot is True
        later = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == later_row["id"]).one()
        assert later.status == "scheduled" and later.occupies_slot is False, (
            "a row whose instant has not arrived is never activated")
        assert s.query(StaffUser).filter(
            StaffUser.id == due_staff["user_id"]).one().role == "assistant"
        assert s.query(StaffUser).filter(
            StaffUser.id == later_staff["user_id"]).one().role == "receptionist"
    actions = [row[3] for row in _history_rows(due_staff["user_id"])]
    assert actions == ["created", "activated", "created", "ended", "activated"], (
        f"the sweep writes history as the routes do: {actions}")

    second = settle_due_assignments()
    assert second["activated"] == 0, "a second pass finds nothing due"
    assert [row[3] for row in _history_rows(due_staff["user_id"])] == actions, (
        "idempotent: no history row is written twice")


def test_a_concurrent_sweep_and_settlement_admit_one_slot_holder():
    """The sweep and a request settlement may race; the index decides."""
    from identity.staff_admin import settle_assignments, settle_due_assignments

    staff = _new_staff("receptionist")
    row = _schedule(staff["user_id"], role="assistant")
    _make_due(row["id"])

    def via_sweep():
        return settle_due_assignments()

    def via_route():
        with db_session() as s:
            return settle_assignments(
                s, organization_id=ORG, staff_user_id=staff["user_id"],
                actor_id="race")

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        sweep_result, route_result = list(
            pool.map(lambda fn: fn(), [via_sweep, via_route]))

    assert sweep_result["failures"] == 0, sweep_result
    assert isinstance(route_result, int), route_result
    with db_session() as s:
        holders = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"],
            StaffRoleAssignment.occupies_slot.is_(True)).count()
        assert holders == 1, "the partial unique index kept one slot holder"
        active = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"],
            StaffRoleAssignment.status == "active").one()
        assert active.role == "assistant"
    actions = [row[3] for row in _history_rows(staff["user_id"])]
    assert actions.count("activated") == 2, (
        f"the first role and the change, once each: {actions}")
    assert actions.count("ended") == 1, actions


def test_a_disabled_staff_member_still_settles_and_reactivation_re_evaluates():
    """`O-VS04FU01-8`: the record does not depend on the person's later status."""
    from identity.staff_admin import settle_due_assignments

    staff = _new_staff("receptionist")
    row = _schedule(staff["user_id"], role="assistant")
    _make_due(row["id"])
    with db_session() as s:
        user = s.query(StaffUser).filter(StaffUser.id == staff["user_id"]).one()
        user.status = "disabled"
        s.commit()

    result = settle_due_assignments()
    assert result["failures"] == 0 and result["activated"] >= 1, result
    with db_session() as s:
        stored = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == row["id"]).one()
        assert stored.status == "active", (
            "what was scheduled is settled even for a disabled person")
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().status == "disabled"

    denied = identity_client.get("/api/v1/staff/me/context",
                                 headers=headers(staff["username"]))
    assert denied.status_code == 403, denied.text
    assert denied.json()["detail"] == "account is not active"

    with db_session() as s:
        user = s.query(StaffUser).filter(StaffUser.id == staff["user_id"]).one()
        user.status = "active"
        s.commit()
    allowed = identity_client.get("/api/v1/staff/me/context",
                                  headers=headers(staff["username"]))
    assert allowed.status_code == 200, allowed.text
    assert allowed.json()["active_role"] == "assistant", (
        "reactivation re-evaluates the current assignment")


# ---------------------------------------------------------------------------
# VS-04-FU-01 — cancelling a scheduled assignment
# ---------------------------------------------------------------------------

def _cancel_url(user_id: str, assignment_id: str) -> str:
    return (f"/api/v1/staff/users/{user_id}/role-assignments/"
            f"{assignment_id}/cancel")


def test_a_cancelled_scheduled_assignment_never_activates():
    """Criterion 3: a withdrawn change is inert from its instant to its record."""
    from identity.staff_admin import settle_due_assignments

    staff = _new_staff("receptionist")
    row = _schedule(staff["user_id"], role="assistant")

    cancelled = identity_client.post(
        _cancel_url(staff["user_id"], row["id"]),
        json={"reason": "no longer needed"}, headers=headers(ADMIN))
    assert cancelled.status_code == 200, cancelled.text
    assert cancelled.json()["status"] == "cancelled"

    _make_due(row["id"])                       # its instant arrives anyway
    result = settle_due_assignments()
    assert result["failures"] == 0, result
    with db_session() as s:
        stored = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == row["id"]).one()
        assert stored.status == "cancelled"
        assert stored.occupies_slot is False
        assert s.query(StaffUser).filter(
            StaffUser.id == staff["user_id"]).one().role == "receptionist"
    context = identity_client.get("/api/v1/staff/me/context",
                                  headers=headers(staff["username"])).json()
    assert context["active_role"] == "receptionist"


def test_cancelling_an_assignment_that_is_not_scheduled_is_refused():
    """`O-VS04FU01-6`: an active role is not cancelled early — 409."""
    staff = _new_staff("receptionist")
    with db_session() as s:
        active_id = s.query(StaffRoleAssignment.id).filter(
            StaffRoleAssignment.staff_user_id == staff["user_id"],
            StaffRoleAssignment.status == "active").scalar()

    refused = identity_client.post(
        _cancel_url(staff["user_id"], active_id), headers=headers(ADMIN))
    assert refused.status_code == 409, refused.text
    assert "scheduled" in refused.json()["detail"]
    with db_session() as s:
        assert s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == active_id).one().status == "active", (
            "a refused cancellation changes nothing")

    row = _schedule(staff["user_id"], role="assistant")
    first = identity_client.post(
        _cancel_url(staff["user_id"], row["id"]), headers=headers(ADMIN))
    assert first.status_code == 200, first.text
    again = identity_client.post(
        _cancel_url(staff["user_id"], row["id"]), headers=headers(ADMIN))
    assert again.status_code == 409, again.text
    with db_session() as s:
        rows = s.query(StaffRoleAssignmentHistory).filter(
            StaffRoleAssignmentHistory.assignment_id == row["id"],
            StaffRoleAssignmentHistory.action == "cancelled").count()
    assert rows == 1, "the refused second cancellation wrote no history"


def test_a_branch_admin_cancels_only_inside_its_branch():
    """Criterion 4: the branch boundary holds, and the refusal is audited."""
    inside = _new_staff("receptionist", branch_id=B1)
    row = _schedule(inside["user_id"], role="assistant")
    with db_session() as s:
        other_id = s.query(StaffUser.id).filter(
            StaffUser.username == COLLEAGUE_B2).scalar()
    outside = identity_client.post(
        f"/api/v1/staff/users/{other_id}/role-assignments",
        json={"role": "assistant", "branch_id": B2,
              "effective_from": (datetime.now(timezone.utc)
                                 + timedelta(days=3)).replace(
                                     microsecond=0).isoformat()},
        headers=headers(ADMIN))
    assert outside.status_code == 201, outside.text
    outside_id = outside.json()["id"]

    allowed = identity_client.post(
        _cancel_url(inside["user_id"], row["id"]),
        headers=headers(BRANCH_ADMIN))
    assert allowed.status_code == 200, allowed.text
    assert allowed.json()["status"] == "cancelled"

    previous = _denials()
    refused = identity_client.post(
        _cancel_url(other_id, outside_id), headers=headers(BRANCH_ADMIN))
    assert refused.status_code == 404, refused.text
    assert refused.json()["detail"] == "not found"
    assert _wait_for_denial(previous) > previous, (
        "the refused cancellation is recorded as a denial")
    with db_session() as s:
        assert s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == outside_id).one().status == "scheduled"


def test_neither_role_can_cancel_across_the_organization_boundary():
    """Criterion 4: another tenant is the same non-disclosing 404 for both roles."""
    with db_session() as s:
        foreign_id = s.query(StaffUser.id).filter(
            StaffUser.username == FOREIGN_STAFF).scalar()
    assignment_id = str(uuid.uuid4())
    with db_session() as s:
        s.add(StaffRoleAssignment(
            id=assignment_id, staff_user_id=foreign_id, organization_id=ORG_B,
            branch_id=BB, scope_type="branch", role="assistant",
            effective_from=datetime.now(timezone.utc) + timedelta(days=3),
            status="scheduled", occupies_slot=False, created_by="test"))
        s.commit()

    for actor in (ADMIN, BRANCH_ADMIN):
        response = identity_client.post(
            _cancel_url(foreign_id, assignment_id), headers=headers(actor))
        assert response.status_code == 404, (actor, response.text)
        assert response.json()["detail"] == "not found"
    with db_session() as s:
        assert s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == assignment_id).one().status == "scheduled"


def test_an_unknown_assignment_id_is_a_404():
    """Criterion 4: no existence oracle — unknown and another person's look alike."""
    staff = _new_staff("receptionist")
    other = _new_staff("receptionist")
    row = _schedule(other["user_id"], role="assistant")

    unknown = identity_client.post(
        _cancel_url(staff["user_id"], str(uuid.uuid4())),
        headers=headers(ADMIN))
    assert unknown.status_code == 404, unknown.text
    someone_elses = identity_client.post(
        _cancel_url(staff["user_id"], row["id"]), headers=headers(ADMIN))
    assert someone_elses.status_code == 404, someone_elses.text
    assert unknown.json() == someone_elses.json() == {"detail": "not found"}
    with db_session() as s:
        assert s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == row["id"]).one().status == "scheduled"


def test_a_cancellation_appends_one_history_row_and_rewrites_none():
    """Criterion 3 and 5: append-only history, exactly one audit event."""
    staff = _new_staff("receptionist")
    with db_session() as s:
        admin_id = s.query(StaffUser.id).filter(
            StaffUser.username == ADMIN).scalar()
    row = _schedule(staff["user_id"], role="assistant")
    before = _history_rows(staff["user_id"])
    assert [item[3] for item in before] == ["created", "activated", "created"]
    with db_session() as s:
        seen = s.query(AuditEvent).filter(
            AuditEvent.action == "staff.role_assignment_cancelled",
            AuditEvent.target_id == staff["user_id"]).count()

    cancelled = identity_client.post(
        _cancel_url(staff["user_id"], row["id"]),
        json={"reason": "position no longer needed"}, headers=headers(ADMIN))
    assert cancelled.status_code == 200, cancelled.text

    after = _history_rows(staff["user_id"])
    assert len(after) == len(before) + 1, "exactly one history row was appended"
    assert after[:len(before)] == before, (
        "the rows that existed before the cancellation are byte-identical")
    (_, assignment_id, role, action, _from, _to, actor_id, reason) = after[-1]
    assert action == "cancelled" and assignment_id == row["id"]
    assert role == "assistant" and actor_id == admin_id
    assert reason == "position no longer needed"
    with db_session() as s:
        events = s.query(AuditEvent).filter(
            AuditEvent.action == "staff.role_assignment_cancelled",
            AuditEvent.target_id == staff["user_id"],
            AuditEvent.actor_id == admin_id).all()
        assert len(events) == seen + 1, "one cancellation, one audit event"
        assert events[-1].actor_role == "org_admin"
        assert events[-1].organization_id == ORG
        assert events[-1].after.get("status") == "cancelled"


def test_a_settlement_that_wins_the_row_makes_the_cancel_a_409():
    """The race of §7: settlement commits first → cancel loses, writes nothing."""
    from identity.staff_admin import settle_due_assignments

    staff = _new_staff("receptionist")
    row = _schedule(staff["user_id"], role="assistant")
    _make_due(row["id"])

    settled = settle_due_assignments()
    assert settled["failures"] == 0 and settled["activated"] >= 1, settled

    refused = identity_client.post(
        _cancel_url(staff["user_id"], row["id"]), headers=headers(ADMIN))
    assert refused.status_code == 409, refused.text
    with db_session() as s:
        stored = s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == row["id"]).one()
        assert stored.status == "active", "the settled row stays active"
        cancelled = s.query(StaffRoleAssignmentHistory).filter(
            StaffRoleAssignmentHistory.assignment_id == row["id"],
            StaffRoleAssignmentHistory.action == "cancelled").count()
        assert cancelled == 0, "the loser wrote no history"
        events = s.query(AuditEvent).filter(
            AuditEvent.action == "staff.role_assignment_cancelled",
            AuditEvent.target_id == staff["user_id"]).count()
        assert events == 0, "the loser wrote no audit event"


def test_two_concurrent_cancellations_leave_one_cancellation():
    """Status-guarded inside the transaction: one 200, one 409, one record."""
    from common.auth import AuthContext
    from identity.staff_admin import AssignmentCancel, cancel_role_assignment

    staff = _new_staff("receptionist")
    row = _schedule(staff["user_id"], role="assistant")
    with db_session() as s:
        admin = s.query(StaffUser).filter(
            StaffUser.username == ADMIN).one()
        auth = AuthContext(
            user_id=admin.id, organization_id=ORG, branch_id=None,
            role="org_admin", username=ADMIN, locale="en", status="active",
            token_payload={})

    def attempt(_):
        try:
            body = cancel_role_assignment(
                staff["user_id"], row["id"],
                AssignmentCancel(reason="two at once"), auth)
            return 200, body["status"]
        except Exception as error:                  # noqa: BLE001 - reported
            status = getattr(error, "status_code", 500)
            return status, str(getattr(error, "detail", error))

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, range(2)))

    codes = sorted(code for code, _ in results)
    assert codes == [200, 409], f"exactly one winner, got {results}"
    with db_session() as s:
        cancelled = s.query(StaffRoleAssignmentHistory).filter(
            StaffRoleAssignmentHistory.assignment_id == row["id"],
            StaffRoleAssignmentHistory.action == "cancelled").count()
        assert cancelled == 1, "the loser wrote no history"
        events = s.query(AuditEvent).filter(
            AuditEvent.action == "staff.role_assignment_cancelled",
            AuditEvent.target_id == staff["user_id"]).count()
        assert events == 1, "one cancellation, one audit event"
