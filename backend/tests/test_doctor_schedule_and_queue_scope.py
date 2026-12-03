"""DR-SCOPE-02 — schedules, queue slips and queue/dashboard counts, proven from the API.

The four live findings (Product Owner browser verification, 2026-12-03, signed in as
``dr_anwar`` — role ``doctor``, doctor record ``demo-dr-004``, branch
``demo-br-002``):

1. ``/patients`` was correct — a doctor saw only their own patients (DR-SCOPE-01).
2. ``/schedules`` listed **other doctors'** sessions (Dr Sabrina Chowdhury,
   Dr Fatima Begum).  DR-SCOPE-01 confined the appointment, patient, queue and
   dashboard reads; the schedules service kept branch scope alone.
3. A **slip button** was offered for a queue entry belonging to another doctor; the
   slip route refused it with the non-disclosing "not found, or you may not view
   it".  The backend was right — the payload never said which entries this caller
   could print, and a queue read that failed left the previous doctor's rows (with
   their slip buttons) on screen.
4. The dashboard tile labelled **Waiting** read 2 beside a queue page showing one
   ``waiting`` and one ``called`` entry: ``queue_length`` is every live entry, and
   the label named one status.

How it runs without touching a real database
--------------------------------------------
Every service reads ``common.database.SessionFactory`` at import time, so the
fixture binds each service module's ``SessionFactory`` to a **disposable SQLite
file** built from the product's own metadata
(:func:`seed.demo_scratch_selfcheck._create_schema`), then mints real JWTs from
real ``staff_users`` rows.  The requests therefore travel the production
dependency chain — token → role → capability → tenant/branch/doctor scope —
against a throwaway file pytest deletes.  ``amsdp``, ``amsdp_demo`` and
``amsdp_test`` are never opened, so this module needs no destructive-test approval
and is safe to run on a workstation (``.clinerules`` §13.5).

What it does not prove
----------------------
SQLite is not PostgreSQL: dialect-specific constraints are not exercised.  The
same assertions against the deployed database are a live-verification step and are
reported as such, never as done.
"""

import os
import sys
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import importlib                                                       # noqa: E402
import jwt                                                             # noqa: E402
import pytest                                                          # noqa: E402
from fastapi.testclient import TestClient                              # noqa: E402
from sqlalchemy import create_engine                                   # noqa: E402
from sqlalchemy.orm import sessionmaker                                 # noqa: E402

from common.auth import _ALGO, _SECRET                                  # noqa: E402
from common.models import (Appointment, Branch, Doctor, Organization,   # noqa: E402
                           Patient, QueueEntry, Schedule, ScheduleSession,
                           StaffDoctorAssignment, StaffUser)
from seed.demo_scratch_selfcheck import _create_schema                  # noqa: E402

#: The fixture's tenant, branches, doctors, schedules and patients.  Fixed ids make
#: a failure readable; nothing outside the scratch file can see them.
ORG = "drs2-org"
BRANCH_A = "drs2-br-a"
BRANCH_B = "drs2-br-b"
DOCTOR_ONE = "drs2-doc-1"        # "Dr Anwar" — the caller under review
DOCTOR_TWO = "drs2-doc-2"        # "Dr Sabrina" — a colleague in the same branch
PATIENT_ONE = "drs2-pat-1"
PATIENT_TWO = "drs2-pat-2"
SCHEDULE_ONE = "drs2-sched-1"
SCHEDULE_TWO = "drs2-sched-2"
SESSION_ONE = "drs2-sess-1"
SESSION_TWO = "drs2-sess-2"
APPOINTMENT_ONE = "drs2-appt-1"
APPOINTMENT_TWO = "drs2-appt-2"

#: Doctor one's day: one waiting, one called, one finished.
ENTRY_WAITING = "drs2-q-1"
ENTRY_CALLED = "drs2-q-2"
ENTRY_COMPLETED = "drs2-q-3"
#: Doctor two's live entry — the row whose slip a doctor must never be offered.
ENTRY_FOREIGN = "drs2-q-4"
#: Yesterday, for the day-boundary assertion.
ENTRY_YESTERDAY = "drs2-q-5"

#: Facility day.  Asia/Dhaka is a fixed +06:00 offset, so this needs no tzdata on a
#: Windows workstation and cannot disagree with ``operational_today``.
TODAY = (datetime.now(timezone.utc) + timedelta(hours=6)).date()
YESTERDAY = TODAY - timedelta(days=1)


#: The modules that hold their own ``SessionFactory`` binding.
_SERVICE_MODULES = (
    "common.auth", "common.audit", "common.denial_audit", "common.timeutil",
    "common.tracking_tokens",
    "scheduling.main", "scheduling.sessions", "scheduling.blocks",
    "queuing.main", "queuing.slip", "queuing.priority", "queuing.recovery",
    "queuing.placement",
    "appointment.main", "appointment.dashboard",
)


def _bind(maker):
    """Point every service module at the scratch session factory.

    Returns the previous bindings so the fixture can put them back: a module left
    pointing at a disposed engine would break every later test in the process.
    """
    previous = {}
    for name in _SERVICE_MODULES:
        try:
            module = importlib.import_module(name)
        except Exception:                                   # pragma: no cover
            continue                                    # optional module absent
        if hasattr(module, "SessionFactory"):
            previous[module] = module.SessionFactory
            module.SessionFactory = maker
    return previous


def _seed(maker):
    """Write the scenario once: two branches, two doctors, two schedules, a queue."""
    session = maker()
    try:
        session.add(Organization(id=ORG, name="Doctor Scope Two Org",
                                 code="DRS2-ORG", timezone="Asia/Dhaka"))
        session.add_all([
            Branch(id=BRANCH_A, organization_id=ORG, name="A", code="DRS2-A"),
            Branch(id=BRANCH_B, organization_id=ORG, name="B", code="DRS2-B"),
        ])
        session.add_all([
            Doctor(id=DOCTOR_ONE, organization_id=ORG, name="Dr One",
                   mobile="01700000001"),
            Doctor(id=DOCTOR_TWO, organization_id=ORG, name="Dr Two",
                   mobile="01700000002"),
        ])
        session.add_all([
            Patient(id=PATIENT_ONE, organization_id=ORG, name="Rahim Uddin",
                    mobile="01800000001"),
            Patient(id=PATIENT_TWO, organization_id=ORG, name="Karim Uddin",
                    mobile="01800000002"),
        ])
        session.flush()
        session.add_all([
            Schedule(id=SCHEDULE_ONE, doctor_id=DOCTOR_ONE,
                     organization_id=ORG, branch_id=BRANCH_A,
                     appointment_model="time_slot", slot_templates=[]),
            Schedule(id=SCHEDULE_TWO, doctor_id=DOCTOR_TWO,
                     organization_id=ORG, branch_id=BRANCH_A,
                     appointment_model="time_slot", slot_templates=[]),
        ])
        session.flush()
        # Monday 09:00–13:00 for each doctor: the two sessions a schedules page
        # used to show side by side to either doctor.
        session.add_all([
            ScheduleSession(id=SESSION_ONE, organization_id=ORG,
                            branch_id=BRANCH_A, schedule_id=SCHEDULE_ONE,
                            doctor_id=DOCTOR_ONE, day_of_week=0,
                            start_time="09:00", end_time="13:00",
                            slot_duration_minutes=15, max_patients=4,
                            status="active"),
            ScheduleSession(id=SESSION_TWO, organization_id=ORG,
                            branch_id=BRANCH_A, schedule_id=SCHEDULE_TWO,
                            doctor_id=DOCTOR_TWO, day_of_week=0,
                            start_time="10:00", end_time="12:00",
                            slot_duration_minutes=15, max_patients=4,
                            status="active"),
        ])
        session.add_all([
            Appointment(id=APPOINTMENT_ONE, organization_id=ORG,
                        branch_id=BRANCH_A, patient_id=PATIENT_ONE,
                        doctor_id=DOCTOR_ONE, appointment_date=TODAY,
                        start_time="09:00", status="IN_QUEUE",
                        token_number="A-001"),
            Appointment(id=APPOINTMENT_TWO, organization_id=ORG,
                        branch_id=BRANCH_A, patient_id=PATIENT_TWO,
                        doctor_id=DOCTOR_TWO, appointment_date=TODAY,
                        start_time="10:00", status="IN_QUEUE",
                        token_number="B-001"),
        ])
        session.flush()

        def entry(entry_id, doctor_id, position, status, day, token, patient_id,
                  appointment_id=None):
            return QueueEntry(id=entry_id, organization_id=ORG,
                              branch_id=BRANCH_A, doctor_id=doctor_id,
                              date=day, position=position, token=token,
                              patient_id=patient_id,
                              appointment_id=appointment_id,
                              entry_source="appointment" if appointment_id
                              else "walk_in",
                              status=status, status_history=[],
                              position_history=[])

        session.add_all([
            entry(ENTRY_WAITING, DOCTOR_ONE, 1, "waiting", TODAY, "T-ONE-1",
                  PATIENT_ONE, APPOINTMENT_ONE),
            entry(ENTRY_CALLED, DOCTOR_ONE, 2, "called", TODAY, "T-ONE-2",
                  PATIENT_ONE, None),
            entry(ENTRY_COMPLETED, DOCTOR_ONE, 3, "completed", TODAY, "T-ONE-3",
                  PATIENT_ONE, None),
            entry(ENTRY_FOREIGN, DOCTOR_TWO, 1, "waiting", TODAY, "T-TWO-1",
                  PATIENT_TWO, APPOINTMENT_TWO),
            entry(ENTRY_YESTERDAY, DOCTOR_ONE, 1, "waiting", YESTERDAY,
                  "T-ONE-0", PATIENT_ONE, None),
        ])
        session.commit()
    finally:
        session.close()


def _user(maker, username, role, *, branch=BRANCH_A, doctor_id=None,
          assignments=()):
    """A staff user plus its explicit doctor assignments (PO-RBAC-01)."""
    session = maker()
    try:
        user = StaffUser(id=str(uuid.uuid4()), organization_id=ORG,
                         branch_id=branch, doctor_id=doctor_id,
                         username=username, password_hash="x",
                         display_name=username, role=role, status="active")
        session.add(user)
        session.flush()
        for assigned in assignments:
            session.add(StaffDoctorAssignment(
                id=str(uuid.uuid4()), staff_user_id=user.id,
                doctor_id=assigned, organization_id=ORG, status="active"))
        session.commit()
        return user.id
    finally:
        session.close()


def _token(user_id, role, *, branch=BRANCH_A):
    payload = {"sub": user_id, "org": ORG, "branch": branch, "role": role,
               "exp": int((datetime.now(timezone.utc)
                           + timedelta(hours=2)).timestamp())}
    return jwt.encode(payload, _SECRET, algorithm=_ALGO)


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """A scratch database, the seeded scenario and one token per persona."""
    path = tmp_path_factory.mktemp("doctor-scope-2") / "scratch.db"
    engine = create_engine(f"sqlite:///{path.as_posix()}",
                           connect_args={"check_same_thread": False})
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    previous = _bind(maker)
    try:
        _seed(maker)
        users = {
            "doctor_one": (_user(maker, "drs2_doc_one", "doctor",
                                 doctor_id=DOCTOR_ONE, assignments=[DOCTOR_ONE]),
                           "doctor"),
            "doctor_orphan": (_user(maker, "drs2_doc_orphan", "doctor"), "doctor"),
            "assistant_one": (_user(maker, "drs2_assist_one", "assistant",
                                    assignments=[DOCTOR_ONE]), "assistant"),
            "receptionist": (_user(maker, "drs2_recep", "receptionist"),
                             "receptionist"),
            "branch_admin": (_user(maker, "drs2_branch_admin", "branch_admin"),
                             "branch_admin"),
            "org_admin": (_user(maker, "drs2_org_admin", "org_admin"), "org_admin"),
        }
        headers = {name: {"Authorization": "Bearer " + _token(uid, role)}
                   for name, (uid, role) in users.items()}
        yield {"maker": maker, "headers": headers, "engine": engine}
    finally:
        for module, factory in previous.items():
            module.SessionFactory = factory
        engine.dispose()


@pytest.fixture(scope="module")
def clients(world):
    """One TestClient per service, sharing the same scratch database."""
    apps = {
        "scheduling": importlib.import_module("scheduling.main").app,
        "queuing": importlib.import_module("queuing.main").app,
        "appointment": importlib.import_module("appointment.main").app,
    }
    return {name: TestClient(app) for name, app in apps.items()}



# ---------------------------------------------------------------------------
# 1. Schedules and sessions — the doctor's own, and nobody else's
# ---------------------------------------------------------------------------

def test_a_doctor_lists_only_their_own_sessions(world, clients):
    """The live finding: Dr Anwar's schedules page listed Dr Sabrina's sessions."""
    r = clients["scheduling"].get(f"/api/v1/branches/{BRANCH_A}/sessions",
                                  headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    assert [row["id"] for row in r.json()] == [SESSION_ONE], r.json()
    assert {row["doctor_id"] for row in r.json()} == {DOCTOR_ONE}


def test_a_doctor_naming_a_colleague_is_refused_by_the_session_list(world, clients):
    """A query parameter can only narrow the scope the token carries."""
    r = clients["scheduling"].get(
        f"/api/v1/branches/{BRANCH_A}/sessions?doctor_id={DOCTOR_TWO}",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text
    # Non-disclosing: byte-identical to an id that does not exist.
    missing = clients["scheduling"].get(
        f"/api/v1/branches/{BRANCH_A}/sessions?doctor_id=does-not-exist",
        headers=world["headers"]["doctor_one"])
    assert missing.status_code == 404
    assert r.json() == missing.json()


def test_a_doctor_sees_only_their_own_schedule_in_the_list(world, clients):
    r = clients["scheduling"].get(f"/api/v1/schedules?branch_id={BRANCH_A}",
                                  headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    assert [row["id"] for row in r.json()] == [SCHEDULE_ONE], r.json()


def test_a_doctor_cannot_list_a_colleagues_schedules_by_doctor_id(world, clients):
    r = clients["scheduling"].get(f"/api/v1/schedules?doctor_id={DOCTOR_TWO}",
                                  headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text


def test_a_doctor_cannot_open_a_colleagues_schedule(world, clients):
    r = clients["scheduling"].get(f"/api/v1/schedules/{SCHEDULE_TWO}",
                                  headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text
    missing = clients["scheduling"].get("/api/v1/schedules/does-not-exist",
                                        headers=world["headers"]["doctor_one"])
    assert missing.status_code == 404
    assert r.json() == missing.json()


def test_a_doctor_cannot_open_a_colleagues_session_list(world, clients):
    r = clients["scheduling"].get(f"/api/v1/schedules/{SCHEDULE_TWO}/sessions",
                                  headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text
    own = clients["scheduling"].get(f"/api/v1/schedules/{SCHEDULE_ONE}/sessions",
                                    headers=world["headers"]["doctor_one"])
    assert own.status_code == 200, own.text
    assert [row["id"] for row in own.json()] == [SESSION_ONE]


def test_a_doctor_cannot_list_a_colleagues_sessions_by_doctor_id(world, clients):
    r = clients["scheduling"].get(f"/api/v1/doctors/{DOCTOR_TWO}/sessions",
                                  headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text
    own = clients["scheduling"].get(f"/api/v1/doctors/{DOCTOR_ONE}/sessions",
                                    headers=world["headers"]["doctor_one"])
    assert own.status_code == 200, own.text
    assert [row["id"] for row in own.json()] == [SESSION_ONE]


def test_a_doctor_cannot_read_a_colleagues_available_slots(world, clients):
    """Published availability is that doctor's availability."""
    r = clients["scheduling"].get(
        f"/api/v1/schedules/{SCHEDULE_TWO}/available-slots?date_str={TODAY}",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text
    own = clients["scheduling"].get(
        f"/api/v1/schedules/{SCHEDULE_ONE}/available-slots?date_str={TODAY}",
        headers=world["headers"]["doctor_one"])
    assert own.status_code == 200, own.text


def test_a_doctor_cannot_read_a_colleagues_blocked_periods(world, clients):
    r = clients["scheduling"].get(f"/api/v1/schedules/{SCHEDULE_TWO}/blocks",
                                  headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text


def test_an_unassigned_doctor_reads_no_schedules_at_all(world, clients):
    """Fail closed: an empty assignment list is 403, never "the whole branch"."""
    listing = clients["scheduling"].get(f"/api/v1/schedules?branch_id={BRANCH_A}",
                                        headers=world["headers"]["doctor_orphan"])
    assert listing.status_code == 403, listing.text
    sessions = clients["scheduling"].get(
        f"/api/v1/branches/{BRANCH_A}/sessions",
        headers=world["headers"]["doctor_orphan"])
    assert sessions.status_code == 403, sessions.text
    one = clients["scheduling"].get(f"/api/v1/schedules/{SCHEDULE_ONE}",
                                    headers=world["headers"]["doctor_orphan"])
    assert one.status_code == 404, one.text


def test_the_front_desk_and_administrators_keep_every_session(world, clients):
    for persona in ("receptionist", "branch_admin", "org_admin"):
        sessions = clients["scheduling"].get(
            f"/api/v1/branches/{BRANCH_A}/sessions",
            headers=world["headers"][persona])
        assert sessions.status_code == 200, (persona, sessions.text)
        assert {row["id"] for row in sessions.json()} == {SESSION_ONE, SESSION_TWO}, persona
        schedules = clients["scheduling"].get(
            f"/api/v1/schedules?branch_id={BRANCH_A}",
            headers=world["headers"][persona])
        assert schedules.status_code == 200, (persona, schedules.text)
        assert {row["id"] for row in schedules.json()} == {SCHEDULE_ONE, SCHEDULE_TWO}, persona



# ---------------------------------------------------------------------------
# 2. The directory mode is not a schedule permission
# ---------------------------------------------------------------------------

def test_the_directory_mode_does_not_widen_schedule_access(world, clients):
    """``branch_directory_read_only`` widens the *directory*, never the roster.

    The Product Owner's instruction for this work package is explicit: the
    visibility setting controls doctor-profile visibility, not schedule access.
    The setting lives on ``organizations.config`` (no migration), so the test can
    flip it without touching the schema.
    """
    session = world["maker"]()
    try:
        org = session.query(Organization).filter(Organization.id == ORG).first()
        previous = dict(org.config or {})
        org.config = {**previous, "doctor_directory": {
            "visibility": "branch_directory_read_only",
            "updated_at": "2026-12-03T00:00:00+00:00",
            "updated_by": "drs2-test",
        }}
        session.commit()
    finally:
        session.close()
    try:
        sessions = clients["scheduling"].get(
            f"/api/v1/branches/{BRANCH_A}/sessions",
            headers=world["headers"]["doctor_one"])
        assert sessions.status_code == 200, sessions.text
        assert [row["id"] for row in sessions.json()] == [SESSION_ONE], sessions.json()
        colleague = clients["scheduling"].get(
            f"/api/v1/schedules/{SCHEDULE_TWO}",
            headers=world["headers"]["doctor_one"])
        assert colleague.status_code == 404, colleague.text
    finally:
        session = world["maker"]()
        try:
            org = session.query(Organization).filter(Organization.id == ORG).first()
            org.config = previous
            session.commit()
        finally:
            session.close()


# ---------------------------------------------------------------------------
# 3. Queue slips — offered only where the route would allow them
# ---------------------------------------------------------------------------

def _queue(world, clients, doctor_id, *, day=TODAY, persona="branch_admin"):
    r = clients["queuing"].get(
        f"/api/v1/queue?doctor_id={doctor_id}&date={day}",
        headers=world["headers"][persona])
    assert r.status_code == 200, r.text
    return r.json()


def test_a_doctor_is_offered_a_slip_only_for_their_own_entries(world, clients):
    """The live finding: a slip button on another doctor's queue entry."""
    body = _queue(world, clients, DOCTOR_ONE, persona="doctor_one")
    assert {e["id"] for e in body["entries"]} == {ENTRY_WAITING, ENTRY_CALLED}
    assert all(e["slip_available"] is True for e in body["entries"]), body["entries"]
    assert ENTRY_FOREIGN not in {e["id"] for e in body["entries"]}


def test_a_doctor_can_open_their_own_slip(world, clients):
    r = clients["queuing"].get(f"/api/v1/queue/{ENTRY_WAITING}/slip",
                               headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    assert r.json()["token"] == "T-ONE-1"


def test_a_doctor_cannot_open_a_colleagues_slip(world, clients):
    r = clients["queuing"].get(f"/api/v1/queue/{ENTRY_FOREIGN}/slip",
                               headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text
    missing = clients["queuing"].get("/api/v1/queue/does-not-exist/slip",
                                     headers=world["headers"]["doctor_one"])
    assert missing.status_code == 404
    assert r.json() == missing.json()


def test_a_doctor_cannot_print_a_colleagues_slip(world, clients):
    """The print route keeps its own authority; the UI change never widened it."""
    r = clients["queuing"].post(f"/api/v1/queue/{ENTRY_FOREIGN}/slip/print",
                                json={"layout": "thermal"},
                                headers=world["headers"]["doctor_one"])
    assert r.status_code in (403, 404), r.text


def test_an_assistant_keeps_the_slip_workflow_for_their_doctor(world, clients):
    body = _queue(world, clients, DOCTOR_ONE, persona="assistant_one")
    assert all(e["slip_available"] is True for e in body["entries"]), body["entries"]
    own = clients["queuing"].get(f"/api/v1/queue/{ENTRY_WAITING}/slip",
                                 headers=world["headers"]["assistant_one"])
    assert own.status_code == 200, own.text
    colleague = clients["queuing"].get(f"/api/v1/queue/{ENTRY_FOREIGN}/slip",
                                       headers=world["headers"]["assistant_one"])
    assert colleague.status_code == 404, colleague.text


def test_the_front_desk_keeps_its_slip_workflow_for_the_branch(world, clients):
    """A receptionist is not doctor-confined: both doctors' entries are printable."""
    body = _queue(world, clients, DOCTOR_TWO, persona="receptionist")
    assert [e["id"] for e in body["entries"]] == [ENTRY_FOREIGN], body["entries"]
    assert body["entries"][0]["slip_available"] is True
    slip = clients["queuing"].get(f"/api/v1/queue/{ENTRY_FOREIGN}/slip",
                                  headers=world["headers"]["receptionist"])
    assert slip.status_code == 200, slip.text


def test_an_administrator_is_offered_the_slip_for_any_entry(world, clients):
    body = _queue(world, clients, DOCTOR_TWO, persona="branch_admin")
    assert body["entries"][0]["slip_available"] is True



# ---------------------------------------------------------------------------
# 4. Queue and dashboard counts — one source, one meaning
# ---------------------------------------------------------------------------

def _dashboard(world, clients, persona="doctor_one", **params):
    query = "&".join(f"{key}={value}" for key, value in params.items())
    r = clients["appointment"].get(
        "/api/v1/dashboard/today" + ("?" + query if query else ""),
        headers=world["headers"][persona])
    assert r.status_code == 200, r.text
    return r.json()


def test_the_queue_reports_each_status_by_name(world, clients):
    body = _queue(world, clients, DOCTOR_ONE)
    counts = body["counts"]
    assert counts["waiting"] == 1, counts
    assert counts["called"] == 1, counts
    assert counts["completed"] == 0, counts       # completed rows are not listed
    assert counts["active"] == 2, counts
    # The named keys agree with the breakdown; `waiting` is not the active total.
    assert body["waiting"] == 1
    assert body["active"] == 2


def test_the_dashboard_and_the_queue_agree_for_the_same_day(world, clients):
    """The live finding: "2 waiting" beside one waiting and one called entry."""
    dash = _dashboard(world, clients, branch_id=BRANCH_A, doctor_id=DOCTOR_ONE)
    queue = _queue(world, clients, DOCTOR_ONE)
    for status in ("waiting", "called", "in_consultation", "skipped", "active"):
        assert dash["queue"][status] == queue["counts"][status], (status, dash["queue"])
    assert dash["queue"]["waiting"] == 1, dash["queue"]
    assert dash["queue"]["called"] == 1, dash["queue"]
    assert dash["queue"]["active"] == 2, dash["queue"]
    # Same operational day on both screens, from the same facility clock.
    assert queue["date"] == dash["date"] == dash["facility_today"]


def test_a_completed_consultation_leaves_the_active_queue(world, clients):
    dash = _dashboard(world, clients, branch_id=BRANCH_A, doctor_id=DOCTOR_ONE)
    assert dash["queue"]["completed"] == 1, dash["queue"]
    assert dash["queue"]["active"] == 2, dash["queue"]
    assert dash["queue"]["waiting"] == 1, dash["queue"]


def test_checked_in_is_not_a_waiting_count(world, clients):
    """``checked_in`` counts appointments; ``queue.waiting`` counts queue entries."""
    dash = _dashboard(world, clients, branch_id=BRANCH_A, doctor_id=DOCTOR_ONE)
    assert dash["checked_in"] == 0, dash          # the appointment is IN_QUEUE
    assert dash["in_queue"] == 1, dash            # an appointment-record tally
    assert dash["queue"]["waiting"] == 1, dash["queue"]   # a queue-entry count
    assert dash["queue"]["active"] == 2, dash["queue"]


def test_no_patient_is_counted_twice_in_the_active_queue(world, clients):
    """Three of doctor one's rows are the same patient; the queue counts rows."""
    dash = _dashboard(world, clients, branch_id=BRANCH_A, doctor_id=DOCTOR_ONE)
    assert dash["queue"]["waiting"] + dash["queue"]["called"] \
        == dash["queue"]["active"], dash["queue"]


def test_yesterdays_queue_is_not_todays(world, clients):
    dash = _dashboard(world, clients, branch_id=BRANCH_A, doctor_id=DOCTOR_ONE)
    yesterday = _queue(world, clients, DOCTOR_ONE, day=YESTERDAY)
    assert [e["id"] for e in yesterday["entries"]] == [ENTRY_YESTERDAY]
    assert yesterday["counts"]["waiting"] == 1
    # The dashboard's day holds today's three entries (waiting, called, completed)
    # and none of yesterday's.
    assert dash["queue"]["active"] + dash["queue"]["completed"] == 3, dash["queue"]

