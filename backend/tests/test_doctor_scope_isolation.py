"""DR-SCOPE-01 — a doctor's server-enforced reach, proven against a scratch database.

The live finding: signed in as ``dr_anwar`` (role ``doctor``, doctor record
``demo-dr-004``, branch ``demo-br-002``) the Product Owner could read another
doctor's appointment and its patient details, saw every doctor in the directory,
read the organization's dashboard for every doctor and the branch-wide BR §43
report.  BR §7.4 limits a doctor to *their own* appointments, queue and schedule;
BR §8.5 requires the doctor-assignment scope to be enforced **in addition to**
the role permission.  This module proves the fix, from the API, not from the
frontend.

How it runs without touching a real database
--------------------------------------------
Every service reads ``common.database.SessionFactory`` at import time, so the
fixture binds each service module's ``SessionFactory`` to a **disposable SQLite
file** built from the product's own metadata (:func:`seed.demo_scratch_selfcheck.
_create_schema`), then mints real JWTs from real ``staff_users`` rows.  The
requests therefore travel the production dependency chain — token → role →
capability → tenant/branch/doctor scope — against a throwaway file that pytest
deletes.  ``amsdp``, ``amsdp_demo`` and ``amsdp_test`` are never opened, so this
module needs no destructive-test approval and is safe to run on a workstation
(``.clinerules`` §13.5).

What it does not prove
----------------------
SQLite is not PostgreSQL: partial unique indexes and dialect-specific
constraints are not exercised here.  The same assertions against the deployed
database remain a live-verification step and are reported as such.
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
                           Patient, QueueEntry, StaffDoctorAssignment,
                           StaffUser)
from seed.demo_scratch_selfcheck import _create_schema                  # noqa: E402

#: The fixture's tenant, branches, doctors and patients.  Fixed ids make a failure
#: readable; nothing outside the scratch file can see them.
ORG = "drs-org"
BRANCH_A = "drs-br-a"
BRANCH_B = "drs-br-b"
DOCTOR_ONE = "drs-doc-1"        # "Dr Anwar" — the caller under review
DOCTOR_TWO = "drs-doc-2"        # "Dr Mizanur" — the other doctor in branch A
DOCTOR_THREE = "drs-doc-3"      # a doctor in another branch
PATIENT_ONE = "drs-pat-1"       # has an appointment with doctor one
PATIENT_TWO = "drs-pat-2"       # has an appointment with doctor two only
PATIENT_THREE = "drs-pat-3"     # has an appointment in branch B only
APPT_ONE = "drs-appt-1"
APPT_TWO = "drs-appt-2"
APPT_THREE = "drs-appt-3"

#: Facility day.  Asia/Dhaka is a fixed +06:00 offset, so this needs no tzdata on
#: a Windows workstation and cannot disagree with ``operational_today``.
TODAY = (datetime.now(timezone.utc) + timedelta(hours=6)).date()

#: The modules that hold their own ``SessionFactory`` binding.
_SERVICE_MODULES = (
    "common.auth", "common.audit", "common.denial_audit", "common.timeutil",
    "appointment.main", "appointment.dashboard", "appointment.reports",
    "appointment.symptoms", "appointment.attendance", "appointment.appt_filters",
    "patient.main", "doctor.main", "doctor.profile", "organization.main",
    "queuing.main",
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
    """Write the scenario once: two branches, three doctors, three patients."""
    session = maker()
    try:
        session.add(Organization(id=ORG, name="Doctor Scope Org", code="DRS-ORG",
                                 timezone="Asia/Dhaka"))
        session.add_all([
            Branch(id=BRANCH_A, organization_id=ORG, name="A", code="DRS-A"),
            Branch(id=BRANCH_B, organization_id=ORG, name="B", code="DRS-B"),
        ])
        session.add_all([
            Doctor(id=DOCTOR_ONE, organization_id=ORG, name="Dr One", mobile="01700000001"),
            Doctor(id=DOCTOR_TWO, organization_id=ORG, name="Dr Two", mobile="01700000002"),
            Doctor(id=DOCTOR_THREE, organization_id=ORG, name="Dr Three", mobile="01700000003"),
        ])
        session.add_all([
            Patient(id=PATIENT_ONE, organization_id=ORG, name="Rahim Uddin", mobile="01800000001"),
            Patient(id=PATIENT_TWO, organization_id=ORG, name="Karim Uddin", mobile="01800000002"),
            Patient(id=PATIENT_THREE, organization_id=ORG, name="Salma Begum", mobile="01800000003"),
        ])
        session.flush()
        # One appointment per (patient, doctor) pair — the only doctor↔patient
        # relationship the data model records, which is what the patient scope is
        # derived from.  All three are in branch A except the third.
        session.add_all([
            Appointment(id=APPT_ONE, organization_id=ORG, branch_id=BRANCH_A,
                        patient_id=PATIENT_ONE, doctor_id=DOCTOR_ONE,
                        appointment_date=TODAY, start_time="09:00",
                        status="CONFIRMED", token_number="A-001"),
            Appointment(id=APPT_TWO, organization_id=ORG, branch_id=BRANCH_A,
                        patient_id=PATIENT_TWO, doctor_id=DOCTOR_TWO,
                        appointment_date=TODAY, start_time="10:00",
                        status="CONFIRMED", token_number="B-001"),
            Appointment(id=APPT_THREE, organization_id=ORG, branch_id=BRANCH_B,
                        patient_id=PATIENT_THREE, doctor_id=DOCTOR_THREE,
                        appointment_date=TODAY, start_time="11:00",
                        status="CONFIRMED", token_number="C-001"),
        ])
        session.flush()
        # A live queue entry for doctor two, so the dashboard's figures can be
        # shown to exclude it from doctor one's day.
        session.add(QueueEntry(id="drs-q-1", organization_id=ORG, branch_id=BRANCH_A,
                               doctor_id=DOCTOR_TWO, date=TODAY, position=1,
                               token="B-001", patient_id=PATIENT_TWO,
                               appointment_id=APPT_TWO, status="waiting"))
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
               "exp": int((datetime.now(timezone.utc) + timedelta(hours=2)).timestamp())}
    return jwt.encode(payload, _SECRET, algorithm=_ALGO)


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """A scratch database, the seeded scenario and one token per persona."""
    path = tmp_path_factory.mktemp("doctor-scope") / "scratch.db"
    engine = create_engine(f"sqlite:///{path.as_posix()}",
                           connect_args={"check_same_thread": False})
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    previous = _bind(maker)
    try:
        _seed(maker)
        users = {
            # The doctor under review: assigned to their own record only.
            "doctor_one": (_user(maker, "drs_doc_one", "doctor",
                                 doctor_id=DOCTOR_ONE, assignments=[DOCTOR_ONE]),
                           "doctor", BRANCH_A),
            # A doctor with the role but no assignment: must fail closed.
            "doctor_orphan": (_user(maker, "drs_doc_orphan", "doctor"),
                              "doctor", BRANCH_A),
            # An assistant assigned to doctor one.
            "assistant_one": (_user(maker, "drs_assist_one", "assistant",
                                    assignments=[DOCTOR_ONE]),
                              "assistant", BRANCH_A),
            "receptionist": (_user(maker, "drs_recep", "receptionist"),
                             "receptionist", BRANCH_A),
            "org_admin": (_user(maker, "drs_org_admin", "org_admin"),
                          "org_admin", BRANCH_A),
            "branch_admin": (_user(maker, "drs_branch_admin", "branch_admin"),
                             "branch_admin", BRANCH_A),
        }
        headers = {name: {"Authorization": "Bearer " + _token(uid, role, branch=branch)}
                   for name, (uid, role, branch) in users.items()}
        yield {"maker": maker, "headers": headers}
    finally:
        for module, factory in previous.items():
            module.SessionFactory = factory
        engine.dispose()




@pytest.fixture(scope="module")
def clients(world):
    """One TestClient per service, sharing the same scratch database."""
    apps = {
        "appointment": importlib.import_module("appointment.main").app,
        "patient": importlib.import_module("patient.main").app,
        "doctor": importlib.import_module("doctor.main").app,
        "organization": importlib.import_module("organization.main").app,
        "queuing": importlib.import_module("queuing.main").app,
    }
    return {name: TestClient(app) for name, app in apps.items()}


# ---------------------------------------------------------------------------
# 1. Another doctor's appointment is not readable — by id or by list
# ---------------------------------------------------------------------------

def test_doctor_reads_their_own_appointment(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/appointments/{APPT_ONE}", headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    assert r.json()["id"] == APPT_ONE


def test_doctor_cannot_read_another_doctors_appointment(world, clients):
    """The live finding: Dr Anwar opened Dr Mizanur's appointment and saw the visit."""
    r = clients["appointment"].get(
        f"/api/v1/appointments/{APPT_TWO}", headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text
    # Non-disclosing: byte-identical to an id that does not exist (.clinerules §3).
    missing = clients["appointment"].get(
        "/api/v1/appointments/does-not-exist",
        headers=world["headers"]["doctor_one"])
    assert missing.status_code == 404
    assert r.json() == missing.json()


def test_doctor_cannot_read_a_branch_b_appointment(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/appointments/{APPT_THREE}", headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text


def test_doctor_cannot_read_another_doctors_attendance(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/appointments/{APPT_TWO}/attendance",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text


def test_doctor_list_contains_only_their_own_appointments(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/appointments?date={TODAY}", headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    rows = r.json()
    assert [row["id"] for row in rows] == [APPT_ONE], rows
    assert {row["doctor_id"] for row in rows} == {DOCTOR_ONE}



def test_doctor_naming_another_doctor_is_refused_by_the_list(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/appointments/list?doctor_id={DOCTOR_TWO}",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text
    page = clients["appointment"].get(
        "/api/v1/appointments/list", headers=world["headers"]["doctor_one"])
    assert page.status_code == 200
    assert {row["doctor_id"] for row in page.json()["items"]} == {DOCTOR_ONE}


def test_the_match_index_counts_only_the_doctors_own_appointments(world, clients):
    r = clients["appointment"].get(
        "/api/v1/appointments/matches?q=Uddin", headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    # Two patients named "Uddin" have appointments today; only doctor one's counts.
    assert r.json()["total"] == 1, r.json()


def test_an_unassigned_doctor_reads_no_appointments_at_all(world, clients):
    r = clients["appointment"].get(
        "/api/v1/appointments/list", headers=world["headers"]["doctor_orphan"])
    assert r.status_code == 403, r.text
    one = clients["appointment"].get(
        f"/api/v1/appointments/{APPT_ONE}", headers=world["headers"]["doctor_orphan"])
    assert one.status_code == 404, one.text


def test_an_assistant_follows_their_assigned_doctor(world, clients):
    own = clients["appointment"].get(
        f"/api/v1/appointments/{APPT_ONE}", headers=world["headers"]["assistant_one"])
    assert own.status_code == 200, own.text
    other = clients["appointment"].get(
        f"/api/v1/appointments/{APPT_TWO}", headers=world["headers"]["assistant_one"])
    assert other.status_code == 404, other.text


# ---------------------------------------------------------------------------
# 2. Patient records: the doctor's own patients, and nobody else's
# ---------------------------------------------------------------------------

def test_doctor_reads_a_patient_they_have_an_appointment_with(world, clients):
    r = clients["patient"].get(
        f"/api/v1/patients/{PATIENT_ONE}", headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    assert r.json()["id"] == PATIENT_ONE


def test_doctor_cannot_read_another_doctors_patient(world, clients):
    r = clients["patient"].get(
        f"/api/v1/patients/{PATIENT_TWO}", headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text
    assert r.json() == clients["patient"].get(
        "/api/v1/patients/nope", headers=world["headers"]["doctor_one"]).json()


def test_doctor_patient_list_is_derived_from_their_own_appointments(world, clients):
    r = clients["patient"].get(
        "/api/v1/patients", headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert [p["id"] for p in body["items"]] == [PATIENT_ONE], body
    assert body["total"] == 1


def test_an_unassigned_doctor_reads_no_patients(world, clients):
    r = clients["patient"].get(
        "/api/v1/patients", headers=world["headers"]["doctor_orphan"])
    assert r.status_code == 403, r.text


def test_the_front_desk_keeps_the_organization_wide_directory(world, clients):
    """BR §6: patients are shared across branches — registration still needs them."""
    r = clients["patient"].get(
        "/api/v1/patients", headers=world["headers"]["receptionist"])
    assert r.status_code == 200, r.text
    assert r.json()["total"] == 3
    # And the registration route still answers the duplicate warning the desk uses.
    created = clients["patient"].post(
        "/api/v1/patients",
        headers=world["headers"]["receptionist"],
        json={"name": "New Patient", "mobile": "01800000009"})
    assert created.status_code == 201, created.text


# ---------------------------------------------------------------------------
# 3. Paging, sorting and filtering never leave the scope
# ---------------------------------------------------------------------------

def test_paging_sorting_and_filters_cannot_escape_the_doctor_scope(world, clients):
    for query in ("?page=1&limit=1", "?page=2&limit=1", "?sort=name&order=asc",
                  "?name=Karim", "?mobile=018", "?q=Uddin",
                  "?sort=mobile&order=desc&limit=100"):
        r = clients["patient"].get(
            "/api/v1/patients" + query, headers=world["headers"]["doctor_one"])
        assert r.status_code == 200, (query, r.status_code, r.text)
        body = r.json()
        assert all(p["id"] == PATIENT_ONE for p in body["items"]), (query, body)


def test_the_page_reports_its_shape_for_the_desk(world, clients):
    r = clients["patient"].get(
        "/api/v1/patients?sort=name&order=asc&page=1&limit=2",
        headers=world["headers"]["receptionist"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["total"] == 4, body          # three seeded + the one just created
    assert body["pages"] == 2
    assert body["limit"] == 2
    assert [p["name"] for p in body["items"]] == ["Karim Uddin", "New Patient"]




# ---------------------------------------------------------------------------
# 4. The doctor directory
# ---------------------------------------------------------------------------

def test_a_doctor_sees_only_their_own_doctor_record(world, clients):
    r = clients["doctor"].get("/api/v1/doctors", headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    assert [d["id"] for d in r.json()["items"]] == [DOCTOR_ONE], r.json()


def test_the_front_desk_and_administrators_keep_the_directory(world, clients):
    for persona in ("receptionist", "org_admin", "branch_admin"):
        r = clients["doctor"].get("/api/v1/doctors", headers=world["headers"][persona])
        assert r.status_code == 200, (persona, r.text)
        assert len(r.json()["items"]) == 3, (persona, r.json())


def test_an_unassigned_doctor_gets_an_empty_directory(world, clients):
    r = clients["doctor"].get("/api/v1/doctors",
                              headers=world["headers"]["doctor_orphan"])
    assert r.status_code == 200, r.text
    assert r.json()["items"] == []


# ---------------------------------------------------------------------------
# 5. The dashboard answers about the caller's own day
# ---------------------------------------------------------------------------

def test_the_doctors_dashboard_counts_only_their_own_day(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/dashboard/today?branch_id={BRANCH_A}",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["doctor_scope"] == [DOCTOR_ONE], body
    assert body["total"] == 1, body          # doctor two's appointment is not counted
    assert body["queue_length"] == 0, body   # doctor two's waiting entry is not counted
    assert [row["doctor_id"] for row in body["per_doctor"]] == [DOCTOR_ONE], body


def test_the_operator_dashboard_still_covers_the_branch(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/dashboard/today?branch_id={BRANCH_A}",
        headers=world["headers"]["branch_admin"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["total"] == 2, body                   # both branch-A appointments
    assert body["queue_length"] == 1, body            # doctor two's live entry
    assert sorted(row["doctor_id"] for row in body["per_doctor"]) == [DOCTOR_ONE, DOCTOR_TWO]


def test_a_doctor_cannot_ask_the_dashboard_about_another_doctor(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/dashboard/today?doctor_id={DOCTOR_TWO}",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text


def test_a_branch_scoped_reader_cannot_widen_to_the_organization(world, clients):
    """No ``branch_id`` means the token's branch, never every branch."""
    r = clients["appointment"].get(
        "/api/v1/dashboard/today", headers=world["headers"]["receptionist"])
    assert r.status_code == 200, r.text
    assert r.json()["scoped_branch_id"] == BRANCH_A, r.json()


def test_a_doctor_cannot_read_the_audit_trail(world, clients):
    r = clients["appointment"].get(
        "/api/v1/dashboard/audit", headers=world["headers"]["doctor_one"])
    assert r.status_code == 403, r.text


def test_an_administrator_keeps_the_audit_panel(world, clients):
    r = clients["appointment"].get(
        "/api/v1/dashboard/audit", headers=world["headers"]["org_admin"])
    assert r.status_code == 200, r.text
    assert isinstance(r.json(), list)


# ---------------------------------------------------------------------------
# 6. Reports: the doctor's own figures, the branch's figures for the branch
# ---------------------------------------------------------------------------

def test_a_doctors_report_covers_only_their_own_appointments(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/reports/operational?date={TODAY}",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["appointments"]["total"] == 1, body["appointments"]
    assert [row["doctor_id"] for row in body["appointments"]["by_doctor"]] == [DOCTOR_ONE]
    assert [row["doctor_id"] for row in body["utilisation"]["by_doctor"]] in ([], [DOCTOR_ONE]), \
        body["utilisation"]


def test_a_doctor_cannot_report_on_another_doctor(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/reports/operational?date={TODAY}&doctor_id={DOCTOR_TWO}",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text


def test_the_branch_report_is_unchanged_for_the_administrator(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/reports/operational?date={TODAY}&branch_id={BRANCH_A}",
        headers=world["headers"]["branch_admin"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["appointments"]["total"] == 2, body["appointments"]
    assert sorted(row["doctor_id"] for row in body["appointments"]["by_doctor"]) == \
        [DOCTOR_ONE, DOCTOR_TWO]
    assert body["reconciliation"]["appointments_total"] == 2


# ---------------------------------------------------------------------------
# 7. Queue: the doctor's own board, and the facility's day reported
# ---------------------------------------------------------------------------

def test_a_doctor_cannot_open_another_doctors_queue(world, clients):
    r = clients["queuing"].get(
        f"/api/v1/queue?doctor_id={DOCTOR_TWO}&date={TODAY}",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 404, r.text


def test_a_doctor_opens_their_own_queue_and_gets_the_facility_day(world, clients):
    r = clients["queuing"].get(
        f"/api/v1/queue?doctor_id={DOCTOR_ONE}&date={TODAY}",
        headers=world["headers"]["doctor_one"])
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["entries"] == [], body          # nothing queued for doctor one today
    assert body["facility_today"] == str(TODAY), body


def test_the_operator_sees_the_live_entry_in_the_branch_queue(world, clients):
    r = clients["queuing"].get(
        f"/api/v1/queue?doctor_id={DOCTOR_TWO}&date={TODAY}",
        headers=world["headers"]["receptionist"])
    assert r.status_code == 200, r.text
    assert [e["id"] for e in r.json()["entries"]] == ["drs-q-1"]


# ---------------------------------------------------------------------------
# 8. Nothing was widened: the write-side rules the review must not disturb
# ---------------------------------------------------------------------------

def test_a_doctor_still_cannot_create_a_branch(world, clients):
    r = clients["organization"].post(
        "/api/v1/branches",
        headers=world["headers"]["doctor_one"],
        json={"name": "Sneaky Branch", "code": "SNK-1", "organization_id": ORG})
    assert r.status_code == 403, r.text


def test_an_administrator_can_still_create_a_branch(world, clients):
    r = clients["organization"].post(
        "/api/v1/branches",
        headers=world["headers"]["org_admin"],
        json={"name": "Legitimate Branch", "code": "LEG-1", "organization_id": ORG})
    assert r.status_code == 201, r.text
    assert r.json()["name"] == "Legitimate Branch"


def test_a_receptionist_still_works_across_their_own_branch(world, clients):
    """The front desk's appointment read is unchanged for its own branch."""
    r = clients["appointment"].get(
        f"/api/v1/appointments/list?branch_id={BRANCH_A}",
        headers=world["headers"]["receptionist"])
    assert r.status_code == 200, r.text
    assert {row["doctor_id"] for row in r.json()["items"]} == {DOCTOR_ONE, DOCTOR_TWO}


def test_a_receptionist_still_cannot_reach_another_branch(world, clients):
    r = clients["appointment"].get(
        f"/api/v1/appointments/list?branch_id={BRANCH_B}",
        headers=world["headers"]["receptionist"])
    assert r.status_code == 404, r.text


def test_the_organisation_administrator_still_sees_every_branch(world, clients):
    r = clients["appointment"].get(
        "/api/v1/appointments/list", headers=world["headers"]["org_admin"])
    assert r.status_code == 200, r.text
    assert {row["id"] for row in r.json()["items"]} == {APPT_ONE, APPT_TWO, APPT_THREE}


# ---------------------------------------------------------------------------
# 9. The scenario is not vacuous
# ---------------------------------------------------------------------------
#
# A test suite that passes because the fixture contains nothing to leak proves
# nothing.  This one asserts the *pre-fix* query — tenant and branch only, which
# is exactly what `GET /api/v1/appointments/{id}` used to run — still returns the
# other doctor's appointment from this fixture, and that the doctor scope is the
# single thing that removes it.  If someone later widens the branch or moves the
# rows, this test fails first and says the isolation proofs above went quiet.

def test_the_other_doctors_appointment_is_only_hidden_by_the_doctor_scope(world):
    session = world["maker"]()
    try:
        rows = session.query(Appointment).filter(
            Appointment.organization_id == ORG,
            Appointment.branch_id == BRANCH_A).all()
        ids = {row.id for row in rows}
        assert {APPT_ONE, APPT_TWO} <= ids, ids       # pre-fix read: both visible
        confined = {row.id for row in rows if row.doctor_id == DOCTOR_ONE}
        assert confined == {APPT_ONE}, confined       # the scope removes the other
    finally:
        session.close()



def test_an_unknown_sort_is_rejected_not_ignored(world, clients):
    r = clients["patient"].get(
        "/api/v1/patients?sort=password_hash",
        headers=world["headers"]["receptionist"])
    assert r.status_code == 422, r.text

