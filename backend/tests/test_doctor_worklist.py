"""DR-WORK-01 — the doctor's day view, upcoming totals and patient history.

What this proves
----------------
The three read routes added in ``appointment/worklist.py`` answer inside the
scope the token already carries, and answer the *same* figures the dashboard
publishes:

* a doctor's day list holds their own appointments only, in their own branch;
* a colleague's ``doctor_id`` is the non-disclosing 404 an unknown id gets;
* the day's bucket counts equal ``/api/v1/dashboard/today``'s for the same day
  and scope — the tile and the list it opens cannot disagree;
* ``bucket`` narrows the rows without changing the counts, and an unknown bucket
  is a 422 rather than an empty page;
* upcoming totals honour the pending definition (booked / awaiting confirmation
  / confirmed), the 7/30/90 windows and the horizon, and ``by_branch`` names the
  branches the pending work sits in;
* one patient's history splits on the **facility's** today into previous and
  upcoming, applies the doctor's assignment scope, answers an out-of-scope
  patient with the same 404 as an unknown id, and carries no clinical text.

How it runs without touching a real database
--------------------------------------------
The same disposable-SQLite approach as ``test_doctor_schedule_and_queue_scope``:
every service module's ``SessionFactory`` is bound to a scratch file built from
the product's own metadata, real JWTs are minted from real ``staff_users`` rows,
and the requests travel the production chain (token → role → capability →
tenant/branch/doctor scope).  ``amsdp``, ``amsdp_demo`` and ``amsdp_test`` are
never opened (``.clinerules`` §13.5).

What it does not prove
----------------------
SQLite is not PostgreSQL: dialect-specific behaviour is not exercised here.  A
run against the demo database is live verification, and is reported separately.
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
from common.models import (Appointment, Branch, Doctor, Organization,   # noqa: E402
                           Patient, QueueEntry, StaffDoctorAssignment,
                           StaffUser)
from seed.demo_scratch_selfcheck import _create_schema                  # noqa: E402

ORG = "drw1-org"
BRANCH_A = "drw1-br-a"
BRANCH_B = "drw1-br-b"
DOCTOR_ONE = "drw1-doc-1"          # the doctor under review, works at both branches
DOCTOR_TWO = "drw1-doc-2"          # a colleague in branch A
PATIENT_ONE = "drw1-pat-1"         # doctor one's patient
PATIENT_TWO = "drw1-pat-2"         # doctor two's patient

TODAY = (datetime.now(timezone.utc) + timedelta(hours=6)).date()
PAST_DAY = TODAY - timedelta(days=5)
DAY_10 = TODAY + timedelta(days=10)
DAY_40 = TODAY + timedelta(days=40)
DAY_100 = TODAY + timedelta(days=100)

#: Doctor one's day in branch A: scheduled, completed, cancelled — and the one
#: whose queue entry this module reads.
APPT_SCHEDULED = "drw1-a1"
APPT_COMPLETED = "drw1-a4"
APPT_CANCELLED = "drw1-a9"
#: Doctor one's appointment in branch B — invisible to a branch-A token.
APPT_OTHER_BRANCH = "drw1-a2"
#: Doctor two's appointment — the row a doctor must never see.
APPT_FOREIGN = "drw1-a3"
#: History and upcoming fixtures.
APPT_PAST = "drw1-a5"
APPT_DAY10 = "drw1-a6"
APPT_DAY40 = "drw1-a7"
APPT_DAY100 = "drw1-a8"

ENTRY_CALLED = "drw1-q1"
ENTRY_FOREIGN = "drw1-q2"

_SERVICE_MODULES = (
    "common.auth", "common.audit", "common.denial_audit", "common.timeutil",
    "common.tracking_tokens",
    "scheduling.main", "scheduling.sessions", "scheduling.blocks",
    "queuing.main", "queuing.slip", "queuing.priority", "queuing.recovery",
    "queuing.placement", "patient.main",
    "appointment.main", "appointment.dashboard", "appointment.worklist",
)


def _bind(maker):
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
    session = maker()
    try:
        session.add(Organization(id=ORG, name="Doctor Work Org", code="DRW1-ORG",
                                 timezone="Asia/Dhaka"))
        session.add_all([
            Branch(id=BRANCH_A, organization_id=ORG, name="A", code="DRW1-A"),
            Branch(id=BRANCH_B, organization_id=ORG, name="B", code="DRW1-B"),
        ])
        session.add_all([
            Doctor(id=DOCTOR_ONE, organization_id=ORG, name="Dr One",
                   mobile="01700000101"),
            Doctor(id=DOCTOR_TWO, organization_id=ORG, name="Dr Two",
                   mobile="01700000102"),
        ])
        session.add_all([
            Patient(id=PATIENT_ONE, organization_id=ORG, name="Rahim Uddin",
                    mobile="01800000101", sex="male"),
            Patient(id=PATIENT_TWO, organization_id=ORG, name="Karim Uddin",
                    mobile="01800000102", sex="male"),
        ])
        session.flush()

        def appointment(appt_id, *, branch, doctor, patient, day, time, status,
                        notes=""):
            return Appointment(
                id=appt_id, organization_id=ORG, branch_id=branch,
                patient_id=patient, doctor_id=doctor, appointment_date=day,
                start_time=time, status=status, notes=notes,
                appointment_type="scheduled", booking_source="reception",
                token_number=appt_id.upper())

        session.add_all([
            appointment(APPT_SCHEDULED, branch=BRANCH_A, doctor=DOCTOR_ONE,
                        patient=PATIENT_ONE, day=TODAY, time="09:00",
                        status="BOOKED", notes="fever"),
            appointment(APPT_COMPLETED, branch=BRANCH_A, doctor=DOCTOR_ONE,
                        patient=PATIENT_ONE, day=TODAY, time="10:00",
                        status="COMPLETED"),
            appointment(APPT_CANCELLED, branch=BRANCH_A, doctor=DOCTOR_ONE,
                        patient=PATIENT_ONE, day=TODAY, time="12:00",
                        status="CANCELLED"),
            appointment(APPT_OTHER_BRANCH, branch=BRANCH_B, doctor=DOCTOR_ONE,
                        patient=PATIENT_ONE, day=TODAY, time="11:00",
                        status="CONFIRMED"),
            appointment(APPT_FOREIGN, branch=BRANCH_A, doctor=DOCTOR_TWO,
                        patient=PATIENT_TWO, day=TODAY, time="09:30",
                        status="IN_QUEUE"),
            appointment(APPT_PAST, branch=BRANCH_A, doctor=DOCTOR_ONE,
                        patient=PATIENT_ONE, day=PAST_DAY, time="09:00",
                        status="COMPLETED", notes="follow-up"),
            appointment(APPT_DAY10, branch=BRANCH_B, doctor=DOCTOR_ONE,
                        patient=PATIENT_ONE, day=DAY_10, time="11:00",
                        status="BOOKED"),
            appointment(APPT_DAY40, branch=BRANCH_A, doctor=DOCTOR_ONE,
                        patient=PATIENT_ONE, day=DAY_40, time="10:00",
                        status="CONFIRMED"),
            appointment(APPT_DAY100, branch=BRANCH_A, doctor=DOCTOR_ONE,
                        patient=PATIENT_ONE, day=DAY_100, time="10:00",
                        status="BOOKED"),
        ])
        session.flush()
        session.add_all([
            QueueEntry(id=ENTRY_CALLED, organization_id=ORG, branch_id=BRANCH_A,
                       doctor_id=DOCTOR_ONE, date=TODAY, position=1,
                       token="Q-1", patient_id=PATIENT_ONE,
                       appointment_id=APPT_SCHEDULED, entry_source="appointment",
                       status="called", status_history=[], position_history=[]),
            QueueEntry(id=ENTRY_FOREIGN, organization_id=ORG, branch_id=BRANCH_A,
                       doctor_id=DOCTOR_TWO, date=TODAY, position=1,
                       token="Q-2", patient_id=PATIENT_TWO,
                       appointment_id=APPT_FOREIGN, entry_source="appointment",
                       status="waiting", status_history=[], position_history=[]),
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
    path = tmp_path_factory.mktemp("doctor-worklist") / "scratch.db"
    engine = create_engine(f"sqlite:///{path.as_posix()}",
                           connect_args={"check_same_thread": False})
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    previous = _bind(maker)
    try:
        _seed(maker)
        users = {
            "doctor_one": (_user(maker, "drw1_doc_one", "doctor",
                                 doctor_id=DOCTOR_ONE, assignments=[DOCTOR_ONE]),
                           "doctor"),
            "doctor_orphan": (_user(maker, "drw1_doc_orphan", "doctor"), "doctor"),
            "assistant_one": (_user(maker, "drw1_assist_one", "assistant",
                                    assignments=[DOCTOR_ONE]), "assistant"),
            "receptionist": (_user(maker, "drw1_recep", "receptionist"),
                             "receptionist"),
            "org_admin": (_user(maker, "drw1_org_admin", "org_admin"), "org_admin"),
        }
        headers = {name: {"Authorization": "Bearer " + _token(uid, role)}
                   for name, (uid, role) in users.items()}
        yield {"maker": maker, "headers": headers, "engine": engine}
    finally:
        for module, factory in previous.items():
            module.SessionFactory = factory
        engine.dispose()


@pytest.fixture(scope="module")
def client(world):
    return TestClient(importlib.import_module("appointment.main").app)


def _get(world, client, path, persona="doctor_one", **params):
    query = "&".join(f"{k}={v}" for k, v in params.items() if v not in (None, ""))
    url = path + ("?" + query if query else "")
    return client.get(url, headers=world["headers"][persona])


def _day(world, client, persona="doctor_one", **params):
    r = _get(world, client, "/api/v1/worklist/day", persona, **params)
    assert r.status_code == 200, r.text
    return r.json()


def _ids(payload):
    return [item["appointment_id"] for item in payload["items"]]


# ---------------------------------------------------------------------------
# 1. The day's list — whose day, which branch, and what each row carries
# ---------------------------------------------------------------------------

def test_a_doctor_day_lists_only_their_own_appointments(world, client):
    body = _day(world, client)
    assert sorted(_ids(body)) == sorted([APPT_SCHEDULED, APPT_COMPLETED,
                                         APPT_CANCELLED]), body
    assert APPT_FOREIGN not in _ids(body), "a colleague's appointment leaked"
    assert APPT_OTHER_BRANCH not in _ids(body), "another branch leaked"
    assert body["doctor_scope"] == [DOCTOR_ONE], body
    assert body["date"] == str(TODAY), body


def test_each_row_carries_what_the_desk_needs_to_act(world, client):
    body = _day(world, client)
    row = next(r for r in body["items"] if r["appointment_id"] == APPT_SCHEDULED)
    assert row["patient_name"] == "Rahim Uddin", row
    assert row["patient_mobile"] == "01800000101", row
    assert row["appointment_time"] == "09:00", row
    assert row["branch_name"] == "A", row
    assert row["doctor_name"] == "Dr One", row
    assert row["reason"] == "fever", row          # the recorded booking reason
    assert row["status_bucket"] == "scheduled", row


def test_the_queue_status_is_a_separate_fact_from_the_appointment_status(world, client):
    body = _day(world, client)
    row = next(r for r in body["items"] if r["appointment_id"] == APPT_SCHEDULED)
    assert row["status"] == "BOOKED", row
    assert row["queue_status"] == "called", row
    # The other two rows are not in the queue at all — not "waiting" by default.
    assert all(r["queue_status"] == "" for r in body["items"]
               if r["appointment_id"] != APPT_SCHEDULED), body["items"]
    assert body["queue"]["called"] == 1, body["queue"]
    assert body["queue"]["waiting"] == 0, body["queue"]


def test_the_day_counts_match_the_dashboard_for_the_same_day_and_scope(world, client):
    body = _day(world, client)
    dashboard = _get(world, client, "/api/v1/dashboard/today").json()
    shared = ["scheduled", "confirmed", "checked_in", "in_queue",
              "in_consultation", "completed", "cancelled", "no_show",
              "rescheduled"]
    for key in shared:
        assert body["counts"][key] == dashboard[key], (
            f"{key}: list {body['counts'][key]} vs dashboard {dashboard[key]}")
    assert body["day_total"] == dashboard["total"], (body["day_total"],
                                                     dashboard["total"])
    assert body["queue"] == dashboard["queue"], (body["queue"], dashboard["queue"])


def test_a_bucket_narrows_the_rows_without_changing_the_counts(world, client):
    body = _day(world, client, bucket="scheduled")
    assert _ids(body) == [APPT_SCHEDULED], body
    assert body["total"] == 1 and body["day_total"] == 3, body
    assert body["counts"]["completed"] == 1, body["counts"]


def test_an_unknown_bucket_is_a_422_not_an_empty_page(world, client):
    r = _get(world, client, "/api/v1/worklist/day", bucket="waiting-room")
    assert r.status_code == 422, r.text


def test_a_malformed_date_is_a_422(world, client):
    r = _get(world, client, "/api/v1/worklist/day", date="3-12-2026")
    assert r.status_code == 422, r.text


def test_a_doctor_naming_a_colleague_is_refused_like_an_unknown_id(world, client):
    foreign = _get(world, client, "/api/v1/worklist/day", doctor_id=DOCTOR_TWO)
    assert foreign.status_code == 404, foreign.text
    missing = _get(world, client, "/api/v1/worklist/day",
                   doctor_id="does-not-exist")
    assert missing.status_code == 404
    assert foreign.json() == missing.json(), "the two 404s must be indistinguishable"


def test_a_doctor_cannot_reach_another_branch_by_naming_it(world, client):
    r = _get(world, client, "/api/v1/worklist/day", branch_id=BRANCH_B)
    assert r.status_code == 404, r.text


def test_an_unassigned_doctor_reads_no_day_at_all(world, client):
    r = _get(world, client, "/api/v1/worklist/day", persona="doctor_orphan")
    assert r.status_code == 403, r.text


def test_an_assistant_reads_the_day_of_the_doctor_they_are_assigned_to(world, client):
    body = _day(world, client, persona="assistant_one")
    assert sorted(_ids(body)) == sorted([APPT_SCHEDULED, APPT_COMPLETED,
                                         APPT_CANCELLED]), body


def test_a_receptionist_reads_the_branch_day_and_sees_the_phone_number(world, client):
    body = _day(world, client, persona="receptionist")
    assert APPT_FOREIGN in _ids(body), body
    assert body["counts"]["in_queue"] == 1, body["counts"]
    assert all(r["patient_mobile"] for r in body["items"]), body["items"]


def test_an_org_admin_reads_every_branch_and_may_narrow_to_one(world, client):
    everything = _day(world, client, persona="org_admin")
    assert APPT_OTHER_BRANCH in _ids(everything), everything
    assert everything["counts"]["confirmed"] == 1, everything["counts"]
    narrowed = _day(world, client, persona="org_admin", branch_id=BRANCH_B)
    assert _ids(narrowed) == [APPT_OTHER_BRANCH], narrowed


# ---------------------------------------------------------------------------
# 2. What is coming — pending totals, windows, and where the work sits
# ---------------------------------------------------------------------------

def _upcoming(world, client, persona="doctor_one", **params):
    r = _get(world, client, "/api/v1/worklist/upcoming", persona, **params)
    assert r.status_code == 200, r.text
    return r.json()


def test_upcoming_counts_only_pending_statuses(world, client):
    body = _upcoming(world, client)
    # Branch A, doctor one: today's BOOKED row and the +40 day CONFIRMED row.
    # The completed and cancelled rows are history; the +100 day booking is
    # beyond the 90-day horizon.
    assert body["total"] == 2, body
    assert body["next_appointment_date"] == str(TODAY), body
    assert [w["days"] for w in body["windows"]] == [7, 30, 90], body["windows"]
    assert [w["count"] for w in body["windows"]] == [1, 1, 2], body["windows"]


def test_a_narrower_horizon_is_refused_rather_than_capping_the_windows(world, client):
    r = _get(world, client, "/api/v1/worklist/upcoming", horizon=7)
    assert r.status_code == 422, r.text


def test_upcoming_is_branch_aware_for_a_doctor_who_works_at_two_branches(world, client):
    body = _upcoming(world, client, persona="org_admin")
    rows = {row["branch_id"]: row["count"] for row in body["by_branch"]}
    assert rows == {BRANCH_A: 2, BRANCH_B: 2}, body["by_branch"]
    assert all(row["branch_name"] for row in body["by_branch"]), body["by_branch"]


def test_upcoming_honours_the_doctor_scope(world, client):
    body = _upcoming(world, client)
    assert body["doctor_scope"] == [DOCTOR_ONE], body
    assert [row["doctor_id"] for row in body["by_doctor"]] == [DOCTOR_ONE], body
    orphan = _get(world, client, "/api/v1/worklist/upcoming", persona="doctor_orphan")
    assert orphan.status_code == 403, orphan.text


# ---------------------------------------------------------------------------
# 3. One patient's history — previous, upcoming, and the scope that gates it
# ---------------------------------------------------------------------------

def _history(world, client, patient=PATIENT_ONE, persona="doctor_one", **params):
    return _get(world, client, f"/api/v1/worklist/patients/{patient}/appointments",
                persona, **params)


def test_history_splits_on_the_facility_today(world, client):
    r = _history(world, client)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["facility_today"] == str(TODAY), body
    assert [row["appointment_id"] for row in body["previous"]] == [APPT_PAST], body
    assert [row["appointment_id"] for row in body["upcoming"]] == [
        APPT_SCHEDULED, APPT_COMPLETED, APPT_CANCELLED, APPT_DAY40,
        APPT_DAY100], body["upcoming"]
    assert body["previous_count"] == 1 and body["upcoming_count"] == 5, body
    assert body["truncated"] is False, body


def test_history_is_the_callers_branch_and_never_a_colleagues_visit(world, client):
    body = _history(world, client).json()
    every = [row for row in body["previous"] + body["upcoming"]]
    assert all(row["branch_id"] == BRANCH_A for row in every), every
    assert all(row["doctor_id"] == DOCTOR_ONE for row in every), every
    assert APPT_OTHER_BRANCH not in [r["appointment_id"] for r in every], every


def test_history_carries_todays_queue_status_only_for_today(world, client):
    body = _history(world, client).json()
    scheduled = next(row for row in body["upcoming"]
                     if row["appointment_id"] == APPT_SCHEDULED)
    assert scheduled["queue_status"] == "called", scheduled
    past = body["previous"][0]
    assert past["queue_status"] == "", past


def test_history_returns_no_clinical_text(world, client):
    body = _history(world, client).json()
    for row in body["previous"] + body["upcoming"]:
        assert "notes" not in row, row
        assert "diagnosis" not in row and "prescription" not in row, row
    scheduled = next(row for row in body["upcoming"]
                     if row["appointment_id"] == APPT_SCHEDULED)
    assert scheduled["reason"] == "fever", scheduled


def test_history_names_the_patient_without_inventing_detail(world, client):
    body = _history(world, client).json()
    assert body["patient"] == {"id": PATIENT_ONE, "name": "Rahim Uddin",
                               "mobile": "01800000101", "sex": "male",
                               "date_of_birth": ""}, body["patient"]


def test_another_doctors_patient_is_the_same_404_as_an_unknown_id(world, client):
    foreign = _history(world, client, patient=PATIENT_TWO)
    assert foreign.status_code == 404, foreign.text
    unknown = _history(world, client, patient="does-not-exist")
    assert unknown.status_code == 404
    assert foreign.json() == unknown.json(), "the two 404s must be indistinguishable"


def test_history_is_refused_for_an_unassigned_doctor(world, client):
    r = _history(world, client, persona="doctor_orphan")
    assert r.status_code == 403, r.text


def test_history_honours_the_branch_the_token_carries(world, client):
    r = _history(world, client, branch_id=BRANCH_B)
    assert r.status_code == 404, r.text


def test_a_receptionist_may_read_either_patients_history_in_their_branch(world, client):
    own = _history(world, client, persona="receptionist")
    assert own.status_code == 200, own.text
    colleague = _history(world, client, patient=PATIENT_TWO, persona="receptionist")
    assert colleague.status_code == 200, colleague.text
    assert [row["appointment_id"] for row in colleague.json()["upcoming"]] == [
        APPT_FOREIGN], colleague.json()


def test_a_short_limit_says_the_history_is_truncated(world, client):
    body = _history(world, client, limit=1).json()
    assert body["truncated"] is True, body
    assert body["previous_count"] + body["upcoming_count"] == 1, body
