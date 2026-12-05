"""D-1 / P2 — the front desk's session-create capability, proven from the API.

What this module proves
-----------------------
Owner decision **D-1** gave the receptionist one new capability,
``schedule.session.create``, and nothing else.  That is a claim about
*authorisation*, so it is proved the only way that means anything: through the
production dependency chain — signed token → role → capability → tenant, branch
and doctor scope — against a **disposable SQLite file** built from the product's
own metadata (the pattern ``test_doctor_scope_isolation`` established, and the
one ``test_schedule_change_requests`` uses for the same reason).

``amsdp``, ``amsdp_demo`` and ``amsdp_test`` are never opened, so this module
needs no destructive-test approval and is safe to run on the workstation
(``.clinerules`` §13.5).  The PostgreSQL-backed scheduling modules are a
different authorisation (A-TD-1) and a different report line.

Covered here, one test each:

* **the capability works** — a receptionist creates a session in their own
  branch and it is stored with the **token's** organization and the schedule's
  branch, with its own ``schedule.session.create`` audit event;
* **it is narrow** — a doctor is refused (403) on the session route, the
  container route and the preview; the administrative roles are unchanged (201);
* **it does not leak the tenant or the branch** — a foreign branch is the same
  non-disclosing 404 an unknown id gets, byte for byte;
* **the empty-container extension is bounded** (PO approval, 2026-12-04) — an
  empty container is allowed and audited, every non-empty body is a 403, a
  container for a doctor **not assigned to the authenticated branch** is refused
  and writes nothing, and the container publishes no availability;
* **D-6** — a request-supplied ``effective_from`` earlier than the facility
  operating day is refused, today's is accepted, and a **stored** historical date
  is never rewritten by an unrelated edit;
* **P2's read-only preview** — one verdict per proposed session with the HTTP
  answer publish will give, the two publishable warnings, a batch that catches
  its own overlap, and proof that previewing writes **nothing**.

What it does **not** prove
--------------------------
SQLite is not PostgreSQL.  ``seed.demo_scratch_selfcheck._create_schema`` drops
the UNIQUE flag from PostgreSQL-only partial indexes for the duration of the DDL,
so the **database-level** duplicate guarantee is not exercised here; the
service-level pre-check is.  The row lock in ``assert_no_conflict``
(``SELECT … FOR UPDATE``) is a no-op on SQLite, so concurrent publishing is not
proven here either and is reported as unrun, never as passing.
"""

import importlib
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import jwt                                                             # noqa: E402
import pytest                                                          # noqa: E402
from fastapi.testclient import TestClient                              # noqa: E402
from sqlalchemy import create_engine                                   # noqa: E402
from sqlalchemy.orm import sessionmaker                                 # noqa: E402

from common.auth import _ALGO, _SECRET                                  # noqa: E402
from common.models import (AuditEvent, Branch, Doctor, DoctorBranch,    # noqa: E402
                           FacilityRoom, Organization, Schedule,
                           ScheduleSession, StaffDoctorAssignment, StaffUser)
from common.timeutil import operational_today                          # noqa: E402
from seed.demo_scratch_selfcheck import _create_schema                  # noqa: E402

ORG = "fd-org"
ORG_B = "fd-org-b"
BRANCH_A = "fd-br-a"              # the receptionist's branch
BRANCH_B = "fd-br-b"              # same tenant, not the receptionist's
BRANCH_X = "fd-br-x"              # another tenant

DOCTOR_ONE = "fd-doc-1"           # assigned to A and B — the ordinary case
DOCTOR_TWO = "fd-doc-2"           # assigned to A only — chamber clash / container
DOCTOR_THREE = "fd-doc-3"         # assigned to B only — the manipulated request
DOCTOR_X = "fd-doc-x"             # another tenant

SCHED_ONE_A = "fd-sched-1a"       # DOCTOR_ONE at branch A
SCHED_ONE_B = "fd-sched-1b"       # DOCTOR_ONE at branch B
SCHED_TWO_A = "fd-sched-2a"       # DOCTOR_TWO at branch A
SCHED_THREE_B = "fd-sched-3b"     # DOCTOR_THREE at branch B
SCHED_X = "fd-sched-x"            # another tenant

ROOM_A = "fd-room-a"              # the one chamber the clash tests share
ROOM_B = "fd-room-b"              # a second active chamber in branch A
ROOM_X = "fd-room-x"              # a chamber in another tenant


def session_body(day=0, start="09:00", end="12:00", *, room_id=ROOM_A, **extra):
    """The POST body a receptionist sends to publish one session."""
    body = {"day_of_week": day, "start_time": start, "end_time": end,
            "room_id": room_id, "slot_duration_minutes": 15, "max_patients": 4}
    body.update(extra)
    return body


#: The modules that hold their own ``SessionFactory`` binding.
_SERVICE_MODULES = (
    "common.auth", "common.audit", "common.denial_audit",
    "scheduling.main", "scheduling.sessions", "scheduling.blocks",
    "scheduling.requests",
)


def _bind(maker):
    """Point every scheduling module at the scratch session factory."""
    previous = {}
    for name in _SERVICE_MODULES:
        try:
            module = importlib.import_module(name)
        except Exception:                                   # pragma: no cover
            continue
        if hasattr(module, "SessionFactory"):
            previous[module] = module.SessionFactory
            module.SessionFactory = maker
    return previous


def _seed(maker):
    """Two tenants, three branches, four doctors, five schedules, three rooms."""
    session = maker()
    try:
        session.add_all([
            Organization(id=ORG, name="Front Desk Org", code="FD-ORG",
                         timezone="Asia/Dhaka"),
            Organization(id=ORG_B, name="Other Org", code="FD-ORG-B",
                         timezone="Asia/Dhaka"),
        ])
        session.add_all([
            Branch(id=BRANCH_A, organization_id=ORG, name="A", code="FD-A"),
            Branch(id=BRANCH_B, organization_id=ORG, name="B", code="FD-B"),
            Branch(id=BRANCH_X, organization_id=ORG_B, name="X", code="FD-X"),
        ])
        session.add_all([
            Doctor(id=DOCTOR_ONE, organization_id=ORG, name="Dr One",
                   mobile="01710000001"),
            Doctor(id=DOCTOR_TWO, organization_id=ORG, name="Dr Two",
                   mobile="01710000002"),
            Doctor(id=DOCTOR_THREE, organization_id=ORG, name="Dr Three",
                   mobile="01710000003"),
            Doctor(id=DOCTOR_X, organization_id=ORG_B, name="Dr X",
                   mobile="01710000004"),
        ])
        session.flush()
        session.add_all([
            DoctorBranch(id="fd-db-1a", doctor_id=DOCTOR_ONE, branch_id=BRANCH_A,
                         status="active"),
            DoctorBranch(id="fd-db-1b", doctor_id=DOCTOR_ONE, branch_id=BRANCH_B,
                         status="active"),
            DoctorBranch(id="fd-db-2a", doctor_id=DOCTOR_TWO, branch_id=BRANCH_A,
                         status="active"),
            DoctorBranch(id="fd-db-3b", doctor_id=DOCTOR_THREE,
                         branch_id=BRANCH_B, status="active"),
        ])
        session.add_all([
            Schedule(id=SCHED_ONE_A, doctor_id=DOCTOR_ONE, organization_id=ORG,
                     branch_id=BRANCH_A, appointment_model="time_slot",
                     slot_templates=[]),
            Schedule(id=SCHED_ONE_B, doctor_id=DOCTOR_ONE, organization_id=ORG,
                     branch_id=BRANCH_B, appointment_model="time_slot",
                     slot_templates=[]),
            Schedule(id=SCHED_TWO_A, doctor_id=DOCTOR_TWO, organization_id=ORG,
                     branch_id=BRANCH_A, appointment_model="time_slot",
                     slot_templates=[]),
            Schedule(id=SCHED_THREE_B, doctor_id=DOCTOR_THREE,
                     organization_id=ORG, branch_id=BRANCH_B,
                     appointment_model="time_slot", slot_templates=[]),
            Schedule(id=SCHED_X, doctor_id=DOCTOR_X, organization_id=ORG_B,
                     branch_id=BRANCH_X, appointment_model="time_slot",
                     slot_templates=[]),
        ])
        session.add_all([
            FacilityRoom(id=ROOM_A, organization_id=ORG, branch_id=BRANCH_A,
                         name="Room A", code="A1", status="active"),
            FacilityRoom(id=ROOM_B, organization_id=ORG, branch_id=BRANCH_A,
                         name="Room B", code="A2", status="active"),
            FacilityRoom(id=ROOM_X, organization_id=ORG_B, branch_id=BRANCH_X,
                         name="Room X", code="X1", status="active"),
        ])
        session.commit()
    finally:
        session.close()


def _user(maker, username, role, *, org=ORG, branch=BRANCH_A, assignments=()):
    """A staff user plus its explicit doctor assignments (PO-RBAC-01)."""
    session = maker()
    try:
        user = StaffUser(id=str(uuid.uuid4()), organization_id=org,
                         branch_id=branch, username=username,
                         password_hash="x", display_name=username, role=role,
                         status="active")
        session.add(user)
        session.flush()
        for assigned in assignments:
            session.add(StaffDoctorAssignment(
                id=str(uuid.uuid4()), staff_user_id=user.id,
                doctor_id=assigned, organization_id=org, status="active"))
        session.commit()
        return user.id
    finally:
        session.close()


def _token(user_id, role, *, org=ORG, branch=BRANCH_A):
    """A signed token, exactly the shape ``common.auth`` verifies."""
    payload = {"sub": user_id, "org": org, "branch": branch, "role": role,
               "exp": int((datetime.now(timezone.utc)
                           + timedelta(hours=2)).timestamp())}
    return jwt.encode(payload, _SECRET, algorithm=_ALGO)


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """A scratch database, the seeded scenario and one token per persona."""
    path = tmp_path_factory.mktemp("front-desk") / "scratch.db"
    engine = create_engine(f"sqlite:///{path.as_posix()}",
                           connect_args={"check_same_thread": False})
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    previous = _bind(maker)
    try:
        _seed(maker)
        users = {
            "receptionist": (_user(maker, "fd_recep", "receptionist"),
                             "receptionist", BRANCH_A, ORG),
            "doctor_one": (_user(maker, "fd_doc_one", "doctor",
                                 assignments=[DOCTOR_ONE]), "doctor",
                           BRANCH_A, ORG),
            "branch_admin_a": (_user(maker, "fd_admin_a", "branch_admin"),
                               "branch_admin", BRANCH_A, ORG),
            "org_admin": (_user(maker, "fd_org_admin", "org_admin"),
                          "org_admin", BRANCH_A, ORG),
            "foreign_admin": (_user(maker, "fd_foreign_admin", "org_admin",
                                    org=ORG_B, branch=BRANCH_X), "org_admin",
                              BRANCH_X, ORG_B),
        }
        headers = {
            name: {"Authorization": "Bearer "
                                   + _token(uid, role, org=org, branch=branch)}
            for name, (uid, role, branch, org) in users.items()}
        yield {"maker": maker, "headers": headers, "engine": engine,
               "users": {name: values[0] for name, values in users.items()}}
    finally:
        for module, factory in previous.items():
            module.SessionFactory = factory
        engine.dispose()


@pytest.fixture(scope="module")
def client(world):
    """One TestClient for the scheduling service, on the scratch database."""
    return TestClient(importlib.import_module("scheduling.main").app)


# ---------------------------------------------------------------------------
# Helpers over the API and the database
# ---------------------------------------------------------------------------

def today(world):
    """The facility operating day the service will judge dates against."""
    session = world["maker"]()
    try:
        return operational_today(session, ORG)
    finally:
        session.close()


def rows(world, model, **filters):
    """Query the scratch database for *model* rows matching *filters*."""
    session = world["maker"]()
    try:
        query = session.query(model)
        for name, value in filters.items():
            query = query.filter(getattr(model, name) == value)
        return query.all()
    finally:
        session.close()


def audit_actions(world, action, target_id=None):
    """The audit events with this action (optionally for one target)."""
    session = world["maker"]()
    try:
        query = session.query(AuditEvent).filter(AuditEvent.action == action)
        if target_id is not None:
            query = query.filter(AuditEvent.target_id == target_id)
        return query.all()
    finally:
        session.close()


def add_session(world, *, session_id, schedule_id, doctor_id, branch_id=BRANCH_A,
                org=ORG, day=6, start="07:00", end="08:00", effective_from=None):
    """Write one session row directly — a *stored* row, not a request."""
    session = world["maker"]()
    try:
        session.add(ScheduleSession(
            id=session_id, organization_id=org, branch_id=branch_id,
            schedule_id=schedule_id, doctor_id=doctor_id, day_of_week=day,
            start_time=start, end_time=end, slot_duration_minutes=15,
            max_patients=4, status="active", effective_from=effective_from))
        session.commit()
    finally:
        session.close()


def preview(client, headers, branch_id, body, *, expect=200):
    """POST a preview batch and return the JSON (asserting the status code)."""
    response = client.post(f"/api/v1/branches/{branch_id}/sessions/preview",
                           json=body, headers=headers)
    assert response.status_code == expect, response.text
    return response.json() if expect == 200 else response


def add_block(world, *, block_id, schedule_id, doctor_id, start_date, end_date,
              start_time=None, end_time=None, branch_id=BRANCH_A):
    """Write one active block — the fixture's version of approved leave."""
    from common.models import ScheduleBlock
    session = world["maker"]()
    try:
        session.add(ScheduleBlock(
            id=block_id, organization_id=ORG, branch_id=branch_id,
            schedule_id=schedule_id, doctor_id=doctor_id,
            start_date=start_date, end_date=end_date, start_time=start_time,
            end_time=end_time, reason="approved leave", status="active"))
        session.commit()
    finally:
        session.close()


# ---------------------------------------------------------------------------
# D-1 — the capability works, and only where it should
# ---------------------------------------------------------------------------

class TestFrontDeskSessionCreate:
    def test_a_receptionist_publishes_a_session_for_their_own_branch(
            self, world, client):
        """201, and the row carries the **token's** org and the schedule's branch.

        The body names neither: ``organization_id`` and ``branch_id`` come from
        the authenticated context and the parent schedule, so a hand-made request
        cannot move a session into another tenant or branch.
        """
        response = client.post(
            f"/api/v1/schedules/{SCHED_ONE_A}/sessions",
            json=session_body(0, "09:00", "12:00"),
            headers=world["headers"]["receptionist"])
        assert response.status_code == 201, response.text
        body = response.json()
        assert body["organization_id"] == ORG
        assert body["branch_id"] == BRANCH_A
        assert body["doctor_id"] == DOCTOR_ONE
        assert body["room_id"] == ROOM_A
        assert body["status"] == "active"
        # Each created session writes its own event, naming the row.
        assert len(audit_actions(world, "schedule.session.create", body["id"])) == 1

    def test_an_organization_administrator_still_publishes_through_schedule_manage(
            self, world, client):
        """The administrative path is unchanged — ``schedule.manage`` still opens it."""
        response = client.post(
            f"/api/v1/schedules/{SCHED_ONE_A}/sessions",
            json=session_body(1, "09:00", "12:00"),
            headers=world["headers"]["org_admin"])
        assert response.status_code == 201, response.text

    def test_a_doctor_cannot_publish_a_session(self, world, client):
        """D-1 gave the capability to the front desk, not to the clinician.

        A doctor holds ``schedule.read`` and ``schedule.request``; neither opens
        this route, and 403 is the answer — the request is authentic and simply
        not permitted, so it is not disguised as a 404.
        """
        response = client.post(
            f"/api/v1/schedules/{SCHED_ONE_A}/sessions",
            json=session_body(2, "09:00", "12:00"),
            headers=world["headers"]["doctor_one"])
        assert response.status_code == 403, response.text

    def test_a_doctor_cannot_create_a_schedule_container(self, world, client):
        """The container route is not a loophole around the session denial."""
        response = client.post(
            "/api/v1/schedules",
            json={"doctor_id": DOCTOR_ONE, "organization_id": ORG,
                  "branch_id": BRANCH_A},
            headers=world["headers"]["doctor_one"])
        assert response.status_code == 403, response.text
        assert rows(world, Schedule, doctor_id=DOCTOR_ONE,
                    branch_id=BRANCH_A) != []

    def test_a_doctor_cannot_preview(self, world, client):
        """A read-only pre-flight is still a write route's entrance (D-1)."""
        response = client.post(
            f"/api/v1/branches/{BRANCH_A}/sessions/preview",
            json={"doctor_id": DOCTOR_ONE,
                  "sessions": [session_body(2, "09:00", "12:00")]},
            headers=world["headers"]["doctor_one"])
        assert response.status_code == 403, response.text


class TestBranchAndTenantIsolation:
    def test_a_session_for_another_branch_is_the_same_404_as_an_unknown_schedule(
            self, world, client):
        """Non-disclosure: "exists in branch B" and "does not exist" must match.

        The schedule named here is a real row of the receptionist's own tenant —
        only its branch is outside the token.  If the two answers differed, the
        difference itself would tell a prober that the id exists (§3).
        """
        headers = world["headers"]["receptionist"]
        foreign = client.post(f"/api/v1/schedules/{SCHED_ONE_B}/sessions",
                              json=session_body(2, "09:00", "12:00"),
                              headers=headers)
        unknown = client.post("/api/v1/schedules/fd-does-not-exist/sessions",
                              json=session_body(2, "09:00", "12:00"),
                              headers=headers)
        assert foreign.status_code == 404, foreign.text
        assert unknown.status_code == 404, unknown.text
        assert foreign.json() == unknown.json()
        assert rows(world, ScheduleSession, schedule_id=SCHED_ONE_B) == []

    def test_a_preview_for_another_branch_is_a_404(self, world, client):
        response = client.post(
            f"/api/v1/branches/{BRANCH_B}/sessions/preview",
            json={"doctor_id": DOCTOR_ONE,
                  "sessions": [session_body(2, "09:00", "12:00")]},
            headers=world["headers"]["receptionist"])
        assert response.status_code == 404, response.text

    def test_another_tenant_cannot_reach_the_schedule_at_all(self, world, client):
        response = client.post(
            f"/api/v1/schedules/{SCHED_ONE_A}/sessions",
            json=session_body(2, "09:00", "12:00"),
            headers=world["headers"]["foreign_admin"])
        assert response.status_code == 404, response.text
        assert rows(world, ScheduleSession, schedule_id=SCHED_ONE_A,
                    day_of_week=2) == []


class TestContainerBoundary:
    """The PO-approved empty-container extension, and its edges.

    Approved 2026-12-04 *with conditions*: a receptionist may create only an
    **empty** container, for a doctor **assigned to the authenticated branch**,
    and the operation is audited.  Every other shape is a 403, and the
    administrative path is untouched.
    """

    def test_an_empty_container_is_allowed_carries_the_token_org_and_is_audited(
            self, world, client):
        response = client.post("/api/v1/schedules", json={
            "doctor_id": DOCTOR_TWO,
            # A spoofed organization in the body is ignored, never trusted.
            "organization_id": ORG_B,
            "branch_id": BRANCH_A,
            "slot_templates": [],
        }, headers=world["headers"]["receptionist"])
        assert response.status_code == 201, response.text
        body = response.json()
        assert body["organization_id"] == ORG, "the organization comes from the token"
        assert body["branch_id"] == BRANCH_A
        assert body["doctor_id"] == DOCTOR_TWO
        assert body["slot_templates"] == []
        assert body["effective_from"] == ""
        assert body["effective_to"] == ""
        assert len(audit_actions(world, "schedule.created", body["id"])) == 1
        # And it publishes nothing: no session, no template, no bookable slot.
        day = (today(world) + timedelta(days=7)).isoformat()
        slots = client.get(
            f"/api/v1/schedules/{body['id']}/available-slots?date_str={day}",
            headers=world["headers"]["org_admin"])
        assert slots.status_code == 200, slots.text
        assert slots.json()["slots"] == []

    @pytest.mark.parametrize("extra", [
        {"slot_templates": [{"day_of_week": 0, "start_time": "09:00",
                             "end_time": "10:00"}]},
        {"effective_from": "2099-01-01"},
        {"effective_to": "2099-12-31"},
        {"appointment_model": "serial"},
    ])
    def test_anything_beyond_an_empty_container_is_refused(
            self, world, client, extra):
        """No hours, no dates, no model — the capability cannot declare a clinic."""
        body = {"doctor_id": DOCTOR_TWO, "organization_id": ORG,
                "branch_id": BRANCH_A}
        body.update(extra)
        response = client.post("/api/v1/schedules", json=body,
                               headers=world["headers"]["receptionist"])
        assert response.status_code == 403, response.text

    def test_a_container_for_a_doctor_outside_the_branch_is_refused(
            self, world, client):
        """The manipulated request: real doctor, real branch, no assignment.

        DOCTOR_THREE is active and inside the tenant but assigned to branch B
        only.  The narrow capability must not create a container it could never
        fill, and a refusal may write nothing at all.
        """
        before = len(rows(world, Schedule, doctor_id=DOCTOR_THREE))
        response = client.post("/api/v1/schedules", json={
            "doctor_id": DOCTOR_THREE, "organization_id": ORG,
            "branch_id": BRANCH_A}, headers=world["headers"]["receptionist"])
        assert response.status_code == 422, response.text
        assert "not assigned to this branch" in response.json()["detail"]
        assert len(rows(world, Schedule, doctor_id=DOCTOR_THREE)) == before

    def test_a_container_in_a_branch_the_caller_does_not_hold_is_a_404(
            self, world, client):
        response = client.post("/api/v1/schedules", json={
            "doctor_id": DOCTOR_ONE, "organization_id": ORG,
            "branch_id": BRANCH_B}, headers=world["headers"]["receptionist"])
        assert response.status_code == 404, response.text

    def test_an_administrator_may_still_prepare_a_schedule_before_the_assignment(
            self, world, client):
        """The assignment condition is the **narrow** path's; admins are unchanged.

        ``schedule.manage`` has always been able to open a schedule and then
        assign the branch — ``create_session`` refuses the session with 422 until
        it does.  Narrowing that would be a behaviour change nobody asked for.
        """
        response = client.post("/api/v1/schedules", json={
            "doctor_id": DOCTOR_THREE, "organization_id": ORG,
            "branch_id": BRANCH_A}, headers=world["headers"]["org_admin"])
        assert response.status_code == 201, response.text


class TestEffectiveFromD6:
    """D-6 — a request-supplied ``effective_from`` may not be in the past.

    The rule is about *requests*.  Stored history is never rewritten, which is the
    second half of the owner's decision and is asserted here rather than assumed.
    """

    def test_a_past_effective_from_is_refused(self, world, client):
        yesterday = today(world) - timedelta(days=1)
        response = client.post(
            f"/api/v1/schedules/{SCHED_ONE_A}/sessions",
            json=session_body(2, "09:00", "12:00",
                              effective_from=yesterday.isoformat()),
            headers=world["headers"]["receptionist"])
        assert response.status_code == 422, response.text
        detail = response.json()["detail"]
        assert "effective_from" in detail
        assert "earlier than the facility operating day" in detail
        # Nothing was written.
        assert rows(world, ScheduleSession, schedule_id=SCHED_ONE_A,
                    day_of_week=2) == []

    def test_the_facility_operating_day_itself_is_accepted(self, world, client):
        """Today is not "the past": the boundary is inclusive, and it is the
        **facility's** day (Asia/Dhaka here), not the server's UTC date."""
        facility_day = today(world)
        response = client.post(
            f"/api/v1/schedules/{SCHED_TWO_A}/sessions",
            json=session_body(3, "09:00", "12:00", room_id=ROOM_B,
                              effective_from=facility_day.isoformat()),
            headers=world["headers"]["receptionist"])
        assert response.status_code == 201, response.text
        assert response.json()["effective_from"] == facility_day.isoformat()

    def test_a_stored_historical_effective_from_is_not_rewritten(
            self, world, client):
        """An unrelated edit leaves history exactly as it was stored."""
        past = today(world) - timedelta(days=30)
        add_session(world, session_id="fd-hist-1", schedule_id=SCHED_TWO_A,
                    doctor_id=DOCTOR_TWO, day=5, start="06:00", end="06:30",
                    effective_from=past)
        response = client.patch("/api/v1/sessions/fd-hist-1",
                                json={"max_patients": 2},
                                headers=world["headers"]["org_admin"])
        assert response.status_code == 200, response.text
        assert response.json()["effective_from"] == past.isoformat()
        assert response.json()["max_patients"] == 2
        stored = rows(world, ScheduleSession, id="fd-hist-1")[0]
        assert stored.effective_from == past

    def test_an_edit_that_supplies_a_past_date_is_refused_and_changes_nothing(
            self, world, client):
        past = today(world) - timedelta(days=60)
        add_session(world, session_id="fd-hist-2", schedule_id=SCHED_TWO_A,
                    doctor_id=DOCTOR_TWO, day=6, start="06:00", end="06:30",
                    effective_from=past)
        response = client.patch(
            "/api/v1/sessions/fd-hist-2",
            json={"effective_from": (today(world) - timedelta(days=1)).isoformat()},
            headers=world["headers"]["org_admin"])
        assert response.status_code == 422, response.text
        assert "operating day" in response.json()["detail"]
        assert rows(world, ScheduleSession, id="fd-hist-2")[0].effective_from == past


class TestScheduleRouteEffectiveFrom:
    """D-6 on the **container** route — owner decision O-P2-1 (approved 2026-12-04).

    ``POST /api/v1/schedules`` is the third surface the owner named, and the one
    that was missing: the session routes refused a past date while the container
    route accepted it, so the laxer answer was reachable with the same token.  The
    judgement goes through the same ``_effective_from`` helper, so the status, the
    wording and the facility-day convention are the session route's — not a second
    copy that can drift.

    The owner also required the *absence* of a date to stay absent: an authorised
    receptionist's empty container must still be creatable and must carry **no
    invented** ``effective_from``.  Both halves are asserted here, because the
    obvious wrong fix (defaulting the column to today) would satisfy the first and
    silently break the second.
    """

    def _container(self, client, headers, doctor_id=DOCTOR_TWO, **extra):
        body = {"doctor_id": doctor_id, "organization_id": ORG,
                "branch_id": BRANCH_A}
        body.update(extra)
        return client.post("/api/v1/schedules", json=body, headers=headers)

    def test_a_past_effective_from_is_refused(self, world, client):
        before = len(rows(world, Schedule))
        response = self._container(
            client, world["headers"]["org_admin"],
            effective_from=(today(world) - timedelta(days=1)).isoformat())
        assert response.status_code == 422, response.text
        detail = response.json()["detail"]
        assert "effective_from" in detail
        assert "earlier than the facility operating day" in detail
        # The refusal quotes the *facility's* day, which is the evidence that the
        # rule runs on ``operational_today`` and not on the server's UTC date.
        assert today(world).isoformat() in detail
        assert len(rows(world, Schedule)) == before, "a refusal writes nothing"

    @pytest.mark.parametrize("offset", [0, 1, 400])
    def test_the_facility_day_today_and_future_are_accepted(self, world, client,
                                                            offset):
        """The floor is *inclusive*, and it is a floor rather than a window."""
        start = today(world) + timedelta(days=offset)
        response = self._container(client, world["headers"]["org_admin"],
                                   doctor_id=DOCTOR_ONE,
                                   effective_from=start.isoformat())
        assert response.status_code == 201, response.text
        body = response.json()
        assert body["effective_from"] == start.isoformat()
        assert rows(world, Schedule, id=body["id"])[0].effective_from == start

    @pytest.mark.parametrize("extra", [{}, {"effective_from": ""}])
    def test_the_receptionist_container_carries_no_invented_date(self, world, client,
                                                                 extra):
        """O-P2-1's second half, on the surface where it matters most.

        An absent (or explicitly empty) ``effective_from`` must stay absent, and
        the empty container must remain creatable — the whole point of the
        narrow extension.  The date is neither defaulted to today nor rejected for
        being missing.
        """
        response = self._container(client, world["headers"]["receptionist"],
                                   **extra)
        assert response.status_code == 201, response.text
        body = response.json()
        assert body["effective_from"] == ""
        stored = rows(world, Schedule, id=body["id"])[0]
        assert stored.effective_from is None, "no date is invented for a container"
        assert stored.effective_to is None
        assert stored.slot_templates == []

    def test_a_receptionist_supplying_a_date_is_still_refused_as_narrow(
            self, world, client):
        """Ordering matters: the capability bound answers 403 before any date test.

        The front desk may not supply an effective date at all, so its refusal must
        stay the narrow-capability 403 rather than becoming a 422 date verdict that
        would tell the caller the date rules and imply a narrower body might pass.
        """
        response = self._container(
            client, world["headers"]["receptionist"],
            effective_from=(today(world) + timedelta(days=30)).isoformat())
        assert response.status_code == 403, response.text

    def test_a_malformed_date_is_still_the_parse_error(self, world, client):
        """F-13 is preserved: the parse runs before the floor, with its own message."""
        response = self._container(client, world["headers"]["org_admin"],
                                   effective_from="2026-13-40")
        assert response.status_code == 422, response.text
        assert "must be a valid YYYY-MM-DD date" in response.json()["detail"]


class TestPreview:
    """P2's read-only pre-flight — the verdict publish will give, and no writes."""

    def _preview(self, world, client, doctor_id, sessions):
        return preview(client, world["headers"]["receptionist"], BRANCH_A,
                       {"doctor_id": doctor_id, "sessions": sessions})

    def test_a_clean_proposal_is_publishable(self, world, client):
        payload = self._preview(world, client, DOCTOR_ONE,
                                [session_body(4, "09:00", "12:00", room_id=ROOM_B)])
        verdict = payload["verdicts"][0]
        assert verdict["verdict"] == "ok"
        assert verdict["status_code"] == 201
        assert verdict["publishable"] is True
        assert verdict["warning"] is False
        assert payload["publishable"] == 1 and payload["refused"] == 0
        assert payload["facility_today"] == today(world).isoformat()
        assert payload["schedule_id"] == SCHED_ONE_A
        assert payload["doctor_name"] == "Dr One"

    def test_an_identical_proposal_is_a_duplicate(self, world, client):
        payload = self._preview(world, client, DOCTOR_ONE,
                                [session_body(0, "09:00", "12:00")])
        verdict = payload["verdicts"][0]
        assert verdict["verdict"] == "duplicate"
        assert verdict["status_code"] == 409
        assert verdict["publishable"] is False
        assert "already exists" in verdict["reason"]

    def test_an_overlapping_window_for_the_same_doctor_is_a_doctor_overlap(
            self, world, client):
        payload = self._preview(world, client, DOCTOR_ONE,
                                [session_body(0, "10:00", "11:00", room_id=ROOM_B)])
        verdict = payload["verdicts"][0]
        assert verdict["verdict"] == "doctor_overlap"
        assert verdict["status_code"] == 409
        # The reason is the sentence publish would answer with.
        assert "this doctor already holds" in verdict["reason"]

    def test_a_chamber_held_by_another_doctor_is_a_chamber_overlap(
            self, world, client):
        payload = self._preview(world, client, DOCTOR_TWO,
                                [session_body(0, "10:00", "11:00")])
        verdict = payload["verdicts"][0]
        assert verdict["verdict"] == "chamber_overlap"
        assert verdict["status_code"] == 409
        assert "this chamber is already booked" in verdict["reason"]

    def test_a_doctor_who_is_not_assigned_to_the_branch_is_refused(
            self, world, client):
        payload = self._preview(world, client, DOCTOR_THREE,
                                [session_body(4, "09:00", "12:00", room_id=ROOM_B)])
        verdict = payload["verdicts"][0]
        assert verdict["verdict"] == "branch_not_assigned"
        assert verdict["status_code"] == 422
        assert "not assigned to this branch" in verdict["reason"]

    def test_a_past_effective_from_is_a_past_date_verdict(self, world, client):
        yesterday = (today(world) - timedelta(days=1)).isoformat()
        payload = self._preview(world, client, DOCTOR_ONE,
                                [session_body(2, "09:00", "12:00",
                                              effective_from=yesterday)])
        verdict = payload["verdicts"][0]
        assert verdict["verdict"] == "past_date"
        assert verdict["status_code"] == 422
        assert "operating day" in verdict["reason"]

    def test_a_batch_that_overlaps_itself_is_caught_without_a_write(
            self, world, client):
        """Row 3 of a publish sees row 1; the preview must say so in advance."""
        payload = self._preview(world, client, DOCTOR_TWO, [
            session_body(6, "09:00", "12:00", room_id=ROOM_B),
            session_body(6, "11:00", "13:00", room_id=ROOM_B)])
        assert payload["verdicts"][0]["verdict"] == "ok"
        assert payload["verdicts"][1]["verdict"] == "doctor_overlap"
        assert payload["verdicts"][1]["status_code"] == 409
        assert payload["publishable"] == 1 and payload["refused"] == 1
        # The only day-6 row for this doctor is the one the D-6 fixture wrote.
        assert len(rows(world, ScheduleSession, doctor_id=DOCTOR_TWO,
                        day_of_week=6)) == 1

    def test_a_window_that_never_opens_is_publishable_with_a_warning(
            self, world, client):
        """A date-bounded session whose weekday falls outside its own range.

        It publishes (201) — the operator chose the dates — but it can never book
        anything, so the preview says so instead of staying silent.
        """
        facility_day = today(world)
        # A weekday with no existing session for this doctor (day 0 and day 1 are
        # taken, and the day must differ from today so the window cannot fit
        # inside a single-day effective range whatever day the suite runs on).
        later = [d for d in range(2, 7) if d != facility_day.weekday()][0]
        payload = self._preview(world, client, DOCTOR_ONE, [
            session_body(later, "09:00", "12:00", room_id=ROOM_B,
                         effective_from=facility_day.isoformat(),
                         effective_to=facility_day.isoformat())])
        verdict = payload["verdicts"][0]
        assert verdict["verdict"] == "outside_effective_range"
        assert verdict["status_code"] == 201
        assert verdict["publishable"] is True
        assert verdict["warning"] is True

    def test_the_preview_writes_nothing(self, world, client):
        """The whole point: a verdict is not a row and not an audit event."""
        sessions_before = len(rows(world, ScheduleSession))
        events_before = len(rows(world, AuditEvent))
        payload = self._preview(world, client, DOCTOR_ONE, [
            session_body(3, "14:00", "16:00", room_id=ROOM_B),
            session_body(0, "09:00", "12:00")])
        assert [v["verdict"] for v in payload["verdicts"]] == ["ok", "duplicate"]
        assert len(rows(world, ScheduleSession)) == sessions_before
        assert len(rows(world, AuditEvent)) == events_before

    def test_an_empty_batch_is_answered_rather_than_refused(self, world, client):
        payload = self._preview(world, client, DOCTOR_ONE, [])
        assert payload["verdicts"] == []
        assert payload["publishable"] == 0 and payload["refused"] == 0

    def test_a_doctor_on_leave_is_a_publishable_warning(self, world, client):
        """A session under an approved block is legitimate — the block wins later.

        A block is unavailability and it wins at booking time (MP-16), so the
        preview warns and still marks the row publishable.  This test runs last
        because the block it writes covers the doctor for the next 30 days.
        """
        start = today(world)
        add_block(world, block_id="fd-block-1", schedule_id=SCHED_TWO_A,
                  doctor_id=DOCTOR_TWO, start_date=start,
                  end_date=start + timedelta(days=30))
        payload = self._preview(world, client, DOCTOR_TWO,
                                [session_body(4, "13:00", "14:00", room_id=ROOM_B)])
        verdict = payload["verdicts"][0]
        assert verdict["verdict"] == "covered_by_leave"
        assert verdict["status_code"] == 201
        assert verdict["publishable"] is True
        assert verdict["warning"] is True
        assert "blocked" in verdict["reason"]
