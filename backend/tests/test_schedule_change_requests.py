"""DR-WORK-04 — the request workflow, proven from the API on a scratch database.

What this module proves
-----------------------
Every assertion travels the production dependency chain — token → role →
capability → tenant/branch/doctor scope — against a **disposable SQLite file**
built from the product's own metadata (the pattern
``test_doctor_schedule_and_queue_scope`` established).  ``amsdp``,
``amsdp_demo`` and ``amsdp_test`` are never opened, so this module needs no
destructive-test approval and is safe to run on a workstation
(``.clinerules`` §13.5).

Covered here, one test each:

* filing is scoped: a doctor files for their own schedule, a colleague's
  schedule and another branch are the same non-disclosing 404, and another
  tenant cannot read the row at all;
* a duplicate and an overlapping request are refused with 409, while a
  non-overlapping one is accepted;
* the impact preview lists the appointments an approval would sit on, and counts
  only the statuses that still occupy a slot;
* approval **requires** the count the reviewer was shown — a stale count is a
  409 and writes nothing — and then creates exactly one block, which
  ``available-slots`` immediately publishes as blocked;
* **no appointment is cancelled, moved or re-stamped** by an approval;
* rejection needs a reason, changes no availability, and is a stored record;
* a doctor cannot approve their own request, a receptionist cannot file one, and
  only the requester may withdraw;
* multi-branch: a branch administrator sees their own branch only, an
  organization administrator sees both, and a doctor's request filed in their
  second branch is routed to that branch's administrator;
* the audit trail holds the submission, both decision events and the block's own
  ``schedule.blocked`` event.

What it does **not** prove
--------------------------
SQLite is not PostgreSQL.  ``seed.demo_scratch_selfcheck._create_schema`` drops
the UNIQUE flag from PostgreSQL-only partial indexes for the duration of the
DDL, so the **database-level** duplicate guarantee is not exercised here; the
service-level pre-check is, and the index's existence and partial clause are
asserted in ``test_schedule_request_contract.py``.  Concurrent approval of the
same request (the ``SELECT … FOR UPDATE`` path) needs a real PostgreSQL server
and is reported as unrun, never as passing.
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
from common.models import (Appointment, AuditEvent, Branch, Doctor,     # noqa: E402
                           Organization, Patient, Schedule, ScheduleBlock,
                           ScheduleChangeRequest, StaffDoctorAssignment,
                           StaffUser)
from seed.demo_scratch_selfcheck import _create_schema                  # noqa: E402

ORG = "scr-org"
ORG_B = "scr-org-b"
BRANCH_A = "scr-br-a"
BRANCH_B = "scr-br-b"
BRANCH_X = "scr-br-x"
DOCTOR_ONE = "scr-doc-1"          # serves branch A and branch B
DOCTOR_TWO = "scr-doc-2"          # a colleague in branch A
DOCTOR_X = "scr-doc-x"            # another tenant
SCHED_ONE_A = "scr-sched-1a"
SCHED_ONE_B = "scr-sched-1b"
SCHED_TWO_A = "scr-sched-2a"
SCHED_X = "scr-sched-x"
PATIENT_ONE = "scr-pat-1"
PATIENT_TWO = "scr-pat-2"
APPT_ONE = "scr-appt-1"           # BOOKED, 09:00 on the future day
APPT_TWO = "scr-appt-2"           # CONFIRMED, 11:30 on the future day
APPT_CANCELLED = "scr-appt-3"     # CANCELLED — occupies nothing
APPT_PAST = "scr-appt-4"          # BOOKED on a past day

#: Facility days.  Asia/Dhaka is a fixed +06:00 offset, so no tzdata is needed
#: on a Windows workstation and the arithmetic cannot drift.
TODAY = (datetime.now(timezone.utc) + timedelta(hours=6)).date()
FUTURE = TODAY + timedelta(days=14)
FUTURE_END = FUTURE + timedelta(days=2)
PAST = TODAY - timedelta(days=14)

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
    """Two tenants, three branches, four schedules and four appointments."""
    session = maker()
    try:
        session.add_all([
            Organization(id=ORG, name="Scratch Org", code="SCR-ORG",
                         timezone="Asia/Dhaka"),
            Organization(id=ORG_B, name="Other Org", code="SCR-ORG-B",
                         timezone="Asia/Dhaka"),
        ])
        session.add_all([
            Branch(id=BRANCH_A, organization_id=ORG, name="A", code="SCR-A"),
            Branch(id=BRANCH_B, organization_id=ORG, name="B", code="SCR-B"),
            Branch(id=BRANCH_X, organization_id=ORG_B, name="X", code="SCR-X"),
        ])
        session.add_all([
            Doctor(id=DOCTOR_ONE, organization_id=ORG, name="Dr One",
                   mobile="01700000011"),
            Doctor(id=DOCTOR_TWO, organization_id=ORG, name="Dr Two",
                   mobile="01700000012"),
            Doctor(id=DOCTOR_X, organization_id=ORG_B, name="Dr X",
                   mobile="01700000013"),
        ])
        session.add_all([
            Patient(id=PATIENT_ONE, organization_id=ORG, name="Rahim Uddin",
                    mobile="01800000011"),
            Patient(id=PATIENT_TWO, organization_id=ORG, name="Karim Uddin",
                    mobile="01800000012"),
        ])
        session.flush()
        session.add_all([
            Schedule(id=SCHED_ONE_A, doctor_id=DOCTOR_ONE, organization_id=ORG,
                     branch_id=BRANCH_A, appointment_model="time_slot",
                     slot_templates=[{
                         "day_of_week": None, "start_time": "09:00",
                         "end_time": "12:00", "slot_duration_minutes": 60,
                         "max_patients": 2}]),
            Schedule(id=SCHED_ONE_B, doctor_id=DOCTOR_ONE, organization_id=ORG,
                     branch_id=BRANCH_B, appointment_model="time_slot",
                     slot_templates=[]),
            Schedule(id=SCHED_TWO_A, doctor_id=DOCTOR_TWO, organization_id=ORG,
                     branch_id=BRANCH_A, appointment_model="time_slot",
                     slot_templates=[]),
            Schedule(id=SCHED_X, doctor_id=DOCTOR_X, organization_id=ORG_B,
                     branch_id=BRANCH_X, appointment_model="time_slot",
                     slot_templates=[]),
        ])
        session.flush()
        session.add_all([
            Appointment(id=APPT_ONE, organization_id=ORG, branch_id=BRANCH_A,
                        patient_id=PATIENT_ONE, doctor_id=DOCTOR_ONE,
                        appointment_date=FUTURE, start_time="09:00",
                        status="BOOKED", token_number="S-001"),
            Appointment(id=APPT_TWO, organization_id=ORG, branch_id=BRANCH_A,
                        patient_id=PATIENT_TWO, doctor_id=DOCTOR_ONE,
                        appointment_date=FUTURE, start_time="11:30",
                        status="CONFIRMED", token_number="S-002"),
            Appointment(id=APPT_CANCELLED, organization_id=ORG,
                        branch_id=BRANCH_A, patient_id=PATIENT_ONE,
                        doctor_id=DOCTOR_ONE, appointment_date=FUTURE,
                        start_time="10:00", status="CANCELLED"),
            Appointment(id=APPT_PAST, organization_id=ORG, branch_id=BRANCH_A,
                        patient_id=PATIENT_ONE, doctor_id=DOCTOR_ONE,
                        appointment_date=PAST, start_time="09:00",
                        status="BOOKED"),
        ])
        session.commit()
    finally:
        session.close()


def _user(maker, username, role, *, org=ORG, branch=BRANCH_A,
          assignments=()):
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
    payload = {"sub": user_id, "org": org, "branch": branch, "role": role,
               "exp": int((datetime.now(timezone.utc)
                           + timedelta(hours=2)).timestamp())}
    return jwt.encode(payload, _SECRET, algorithm=_ALGO)


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """A scratch database, the seeded scenario and one token per persona."""
    path = tmp_path_factory.mktemp("dr-work-04") / "scratch.db"
    engine = create_engine(f"sqlite:///{path.as_posix()}",
                           connect_args={"check_same_thread": False})
    _create_schema(engine)
    maker = sessionmaker(bind=engine, expire_on_commit=False)
    previous = _bind(maker)
    try:
        _seed(maker)
        users = {
            "doctor_one": (_user(maker, "scr_doc_one", "doctor",
                                 assignments=[DOCTOR_ONE]), "doctor",
                           BRANCH_A, ORG),
            "doctor_one_b": (_user(maker, "scr_doc_one_b", "doctor",
                                   branch=BRANCH_B,
                                   assignments=[DOCTOR_ONE]), "doctor",
                             BRANCH_B, ORG),
            "doctor_two": (_user(maker, "scr_doc_two", "doctor",
                                 assignments=[DOCTOR_TWO]), "doctor",
                           BRANCH_A, ORG),
            "receptionist": (_user(maker, "scr_recep", "receptionist"),
                             "receptionist", BRANCH_A, ORG),
            "branch_admin_a": (_user(maker, "scr_admin_a", "branch_admin"),
                               "branch_admin", BRANCH_A, ORG),
            "branch_admin_b": (_user(maker, "scr_admin_b", "branch_admin",
                                     branch=BRANCH_B), "branch_admin",
                               BRANCH_B, ORG),
            "org_admin": (_user(maker, "scr_org_admin", "org_admin"),
                          "org_admin", BRANCH_A, ORG),
            "foreign_admin": (_user(maker, "scr_foreign_admin", "org_admin",
                                    org=ORG_B, branch=BRANCH_X), "org_admin",
                              BRANCH_X, ORG_B),
        }
        headers = {
            name: {"Authorization": "Bearer "
                                   + _token(uid, role, org=org, branch=branch)}
            for name, (uid, role, branch, org) in users.items()}
        yield {"maker": maker, "headers": headers,
               "users": {name: values[0] for name, values in users.items()},
               "engine": engine}
    finally:
        for module, factory in previous.items():
            module.SessionFactory = factory
        engine.dispose()


@pytest.fixture(scope="module")
def client(world):
    """One TestClient for the scheduling service, on the scratch database."""
    return TestClient(importlib.import_module("scheduling.main").app)


# ---------------------------------------------------------------------------
# Helpers over the API
# ---------------------------------------------------------------------------

def file_request(client, headers, schedule_id, *, kind="planned_leave",
                 start=FUTURE.isoformat(), end=FUTURE_END.isoformat(),
                 start_time=None, end_time=None, reason="family wedding",
                 expect=201):
    """File a request and return its payload (asserting the status code)."""
    body = {"request_type": kind, "start_date": start, "end_date": end,
            "reason": reason}
    if start_time:
        body["start_time"] = start_time
    if end_time:
        body["end_time"] = end_time
    response = client.post(f"/api/v1/schedules/{schedule_id}/requests",
                           json=body, headers=headers)
    assert response.status_code == expect, response.text
    return response.json() if expect == 201 else response


def impact_of(client, headers, request_id, expect=200):
    response = client.get(f"/api/v1/schedule-requests/{request_id}/impact",
                          headers=headers)
    assert response.status_code == expect, response.text
    return response.json() if expect == 200 else response


def blocks_of(client, headers, schedule_id):
    response = client.get(f"/api/v1/schedules/{schedule_id}/blocks",
                          headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def availability(client, headers, schedule_id, day=FUTURE.isoformat()):
    response = client.get(
        f"/api/v1/schedules/{schedule_id}/available-slots?date_str={day}",
        headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def window(offset, days=2):
    """A future window that no other test uses — keeps overlap checks honest."""
    start = FUTURE + timedelta(days=offset)
    return start.isoformat(), (start + timedelta(days=days - 1)).isoformat()


# ---------------------------------------------------------------------------
# Filing
# ---------------------------------------------------------------------------

def test_filing_creates_a_pending_request_and_no_block(world, client):
    start, end = window(30)
    filed = file_request(client, world["headers"]["doctor_one"], SCHED_ONE_A,
                         kind="sick_leave", start=start, end=end,
                         reason="influenza")
    assert filed["status"] == "pending"
    # The scope comes from the schedule, never from the body.
    assert filed["doctor_id"] == DOCTOR_ONE
    assert filed["branch_id"] == BRANCH_A
    assert filed["schedule_id"] == SCHED_ONE_A
    assert filed["organization_id"] == ORG
    assert filed["requested_by"] == world["users"]["doctor_one"]
    assert filed["type_label"] == "sick leave"
    assert filed["window_label"] == "all day"
    assert filed["applied_block_id"] == ""
    # A pending request changes nothing: no block exists for this schedule.
    assert blocks_of(client, world["headers"]["doctor_one"],
                     SCHED_ONE_A) == []


def test_the_doctors_own_list_shows_the_request_they_filed(world, client):
    listed = client.get(f"/api/v1/schedules/{SCHED_ONE_A}/requests",
                        headers=world["headers"]["doctor_one"])
    assert listed.status_code == 200, listed.text
    assert [row["request_type"] for row in listed.json()].count("sick_leave") == 1


def test_a_duplicate_pending_request_is_refused(world, client):
    start, end = window(10)
    first = file_request(client, world["headers"]["doctor_one"], SCHED_ONE_A,
                         start=start, end=end, reason="family wedding")
    again = file_request(client, world["headers"]["doctor_one"], SCHED_ONE_A,
                         start=start, end=end, reason="family wedding",
                         expect=409)
    assert "duplicate_request" in again.text
    assert first["id"]


def test_an_overlapping_request_of_another_type_is_a_conflict(world, client):
    start, end = window(10)
    overlapping = file_request(client, world["headers"]["doctor_one"],
                               SCHED_ONE_A, kind="sick_leave", start=start,
                               end=end, reason="same days", expect=409)
    assert "conflict_request" in overlapping.text
    # A window wholly outside the pending one is accepted.
    outside = file_request(client, world["headers"]["doctor_one"],
                           SCHED_ONE_A, start=window(20)[0],
                           end=window(20)[1], reason="later in the month")
    assert outside["status"] == "pending"


def test_a_doctor_cannot_file_for_a_colleagues_schedule(world, client):
    start, end = window(50)
    refused = file_request(client, world["headers"]["doctor_one"],
                           SCHED_TWO_A, start=start, end=end,
                           reason="not mine", expect=404)
    missing = file_request(client, world["headers"]["doctor_one"],
                           "does-not-exist", start=start, end=end,
                           reason="not mine", expect=404)
    # Non-disclosing: a colleague's schedule answers exactly like an unknown id.
    assert refused.json() == missing.json()


def test_a_doctor_cannot_file_into_another_branch(world, client):
    start, end = window(55)
    refused = file_request(client, world["headers"]["doctor_one"],
                           SCHED_ONE_B, start=start, end=end,
                           reason="wrong branch", expect=404)
    assert refused.status_code == 404


def test_a_multi_branch_doctor_files_in_the_branch_their_session_carries(
        world, client):
    start, end = window(60)
    filed = file_request(client, world["headers"]["doctor_one_b"],
                         SCHED_ONE_B, kind="adjusted_hours", start=start,
                         end=end, start_time="09:00", end_time="11:00",
                         reason="morning theatre list")
    assert filed["branch_id"] == BRANCH_B
    assert filed["window_label"] == "09:00–11:00"
    assert filed["whole_day"] is False


@pytest.fixture(scope="module")
def approval(world, client):
    """One pending 09:00–10:00 request over ``APPT_ONE``, filed once.

    The decision tests share it deliberately: the preview, the refusal of a stale
    acknowledgement, the approval itself and the "no appointment moved" property
    are four observations of **one** approval, which is what makes the last one
    meaningful.
    """
    start, end = window(0)
    return file_request(client, world["headers"]["doctor_one"], SCHED_ONE_A,
                        start=start, end=end, start_time="09:00",
                        end_time="10:00", reason="clinic meeting")


def test_the_impact_preview_lists_the_appointments_inside_the_window(
        world, client, approval):
    preview = impact_of(client, world["headers"]["branch_admin_a"],
                        approval["id"])
    assert preview["total"] == 1
    assert [row["id"] for row in preview["appointments"]] == [APPT_ONE]
    # The statuses that still occupy a slot are the only ones counted: the
    # cancelled 10:00 booking and the past booking are absent.
    assert preview["impact"]["by_status"] == {"BOOKED": 1}
    assert preview["enforceable"]["enforceable"] is True
    assert "does not cancel" in preview["rule"]


# ---------------------------------------------------------------------------
# Deciding: the impact gate, the block, and the appointments nobody moved
# ---------------------------------------------------------------------------

def test_a_doctor_cannot_approve_their_own_request(world, client, approval):
    refused = client.post(
        f"/api/v1/schedule-requests/{approval['id']}/approve",
        json={"acknowledge_impact": 1, "reason": "self"},
        headers=world["headers"]["doctor_one"])
    # ``schedule.approve`` is not a doctor capability, so the route never runs.
    assert refused.status_code == 403, refused.text


def test_approval_with_a_stale_impact_count_writes_nothing(
        world, client, approval):
    refused = client.post(
        f"/api/v1/schedule-requests/{approval['id']}/approve",
        json={"acknowledge_impact": 7, "reason": "looks fine"},
        headers=world["headers"]["branch_admin_a"])
    assert refused.status_code == 409, refused.text
    assert "impact_mismatch" in refused.text
    # Nothing was written: no block, and the request is still pending.
    listed = client.get(
        "/api/v1/schedule-requests?status=pending",
        headers=world["headers"]["branch_admin_a"]).json()
    assert any(row["id"] == approval["id"] for row in listed)
    assert blocks_of(client, world["headers"]["branch_admin_a"],
                     SCHED_ONE_A) == []
    # The availability read is untouched as well.
    assert availability(client, world["headers"]["branch_admin_a"],
                        SCHED_ONE_A)["blocked_slot_count"] == 0


def test_approval_creates_exactly_one_block_and_records_the_decision(
        world, client, approval):
    approved = client.post(
        f"/api/v1/schedule-requests/{approval['id']}/approve",
        json={"acknowledge_impact": 1, "reason": "approved by the clinic"},
        headers=world["headers"]["branch_admin_a"])
    assert approved.status_code == 200, approved.text
    payload = approved.json()
    assert payload["request"]["status"] == "approved"
    assert payload["request"]["decision_reason"] == "approved by the clinic"
    assert payload["request"]["decided_by"] == world["users"]["branch_admin_a"]
    assert payload["request"]["impact"]["acknowledged"] == 1
    # The block carries the doctor's own words and the kind of absence.
    block = payload["block"]
    assert block["reason"] == "planned leave: clinic meeting"
    assert block["start_time"] == "09:00" and block["end_time"] == "10:00"
    assert block["status"] == "active"
    assert payload["request"]["applied_block_id"] == block["id"]
    assert [row["id"] for row in blocks_of(
        client, world["headers"]["branch_admin_a"], SCHED_ONE_A)] \
        == [block["id"]]


def test_approval_never_cancels_moves_or_reschedules_an_appointment(
        world, client, approval):
    """The whole point of showing the consequences first (work order, rule 6)."""
    with world["maker"]() as session:
        rows = {row.id: row for row in session.query(Appointment).filter(
            Appointment.id.in_([APPT_ONE, APPT_TWO, APPT_CANCELLED,
                                APPT_PAST])).all()}
        assert rows[APPT_ONE].status == "BOOKED"
        assert rows[APPT_TWO].status == "CONFIRMED"
        assert rows[APPT_CANCELLED].status == "CANCELLED"
        assert rows[APPT_ONE].rescheduled_to is None
        assert rows[APPT_ONE].rescheduled_from is None
        assert rows[APPT_ONE].appointment_date == FUTURE
        assert rows[APPT_ONE].start_time == "09:00"
        # ``status_history`` is the product's own record of a transition: an
        # approval that had moved this booking would have appended to it.
        assert not (rows[APPT_ONE].status_history or [])


def test_the_approved_window_is_published_as_blocked(world, client, approval):
    slots = availability(client, world["headers"]["branch_admin_a"],
                         SCHED_ONE_A)
    assert slots["blocked_slot_count"] == 1
    blocked = [slot for slot in slots["slots"] if slot["blocked"]]
    assert [(slot["start_time"], slot["end_time"]) for slot in blocked] \
        == [("09:00", "10:00")]
    # A blocked slot publishes zero availability rather than disappearing.
    assert blocked[0]["available"] == 0
    # The 11:00 hour is untouched: a window blocks only its own hours.
    later = [slot for slot in slots["slots"]
             if slot["start_time"] == "11:00"][0]
    assert later["blocked"] is False


def test_a_decided_request_cannot_be_decided_again(world, client, approval):
    again = client.post(
        f"/api/v1/schedule-requests/{approval['id']}/approve",
        json={"acknowledge_impact": 1, "reason": "again"},
        headers=world["headers"]["branch_admin_a"])
    assert again.status_code == 409, again.text
    assert "already_decided" in again.text


def test_a_rejection_needs_a_reason_and_changes_no_availability(world, client):
    start, end = window(40)
    filed = file_request(client, world["headers"]["doctor_one"], SCHED_ONE_A,
                         kind="schedule_change", start=start, end=end,
                         reason="wants the afternoon off")
    no_reason = client.post(
        f"/api/v1/schedule-requests/{filed['id']}/reject", json={},
        headers=world["headers"]["branch_admin_a"])
    assert no_reason.status_code == 422, no_reason.text
    assert "decision_reason_required" in no_reason.text

    rejected = client.post(
        f"/api/v1/schedule-requests/{filed['id']}/reject",
        json={"reason": "that week is fully booked"},
        headers=world["headers"]["branch_admin_a"])
    assert rejected.status_code == 200, rejected.text
    assert rejected.json()["status"] == "rejected"
    assert rejected.json()["decision_reason"] == "that week is fully booked"
    assert rejected.json()["applied_block_id"] == ""
    # No block was created for that window.
    rows = blocks_of(client, world["headers"]["branch_admin_a"], SCHED_ONE_A)
    assert all(row["start_date"] != start for row in rows)


def test_a_receptionist_cannot_file(world, client):
    start, end = window(70)
    filing = file_request(client, world["headers"]["receptionist"],
                          SCHED_ONE_A, start=start, end=end,
                          reason="not mine to file", expect=403)
    assert filing.status_code == 403


# ---------------------------------------------------------------------------
# Withdrawal
# ---------------------------------------------------------------------------

def test_only_the_requester_may_withdraw_and_only_once(world, client):
    start, end = window(80)
    filed = file_request(client, world["headers"]["doctor_one"], SCHED_ONE_A,
                         start=start, end=end, reason="changed my mind")
    # An administrator holds ``schedule.request`` through the namespace, so the
    # refusal is the requester rule, not the capability list.
    not_theirs = client.post(
        f"/api/v1/schedule-requests/{filed['id']}/withdraw",
        json={"reason": "administrator tidying up"},
        headers=world["headers"]["org_admin"])
    assert not_theirs.status_code == 403, not_theirs.text
    assert "requester_only" in not_theirs.text

    withdrawn = client.post(
        f"/api/v1/schedule-requests/{filed['id']}/withdraw",
        json={"reason": "changed my mind"},
        headers=world["headers"]["doctor_one"])
    assert withdrawn.status_code == 200, withdrawn.text
    assert withdrawn.json()["status"] == "withdrawn"
    # The row is history, not a delete, and it can no longer be approved.
    again = client.post(
        f"/api/v1/schedule-requests/{filed['id']}/withdraw", json={},
        headers=world["headers"]["doctor_one"])
    assert again.status_code == 409, again.text
    approve = client.post(
        f"/api/v1/schedule-requests/{filed['id']}/approve",
        json={"acknowledge_impact": 0},
        headers=world["headers"]["branch_admin_a"])
    assert approve.status_code == 409, approve.text


# ---------------------------------------------------------------------------
# Multi-branch and tenant scope
# ---------------------------------------------------------------------------

def test_the_queue_is_branch_scoped_and_the_organization_sees_both(
        world, client):
    in_a = client.get("/api/v1/schedule-requests",
                      headers=world["headers"]["branch_admin_a"]).json()
    in_b = client.get("/api/v1/schedule-requests",
                      headers=world["headers"]["branch_admin_b"]).json()
    everywhere = client.get("/api/v1/schedule-requests",
                            headers=world["headers"]["org_admin"]).json()
    assert {row["branch_id"] for row in in_a} == {BRANCH_A}
    assert {row["branch_id"] for row in in_b} == {BRANCH_B}
    assert in_b, "the branch-B request must reach the branch-B administrator"
    assert {row["branch_id"] for row in everywhere} == {BRANCH_A, BRANCH_B}
    assert len(everywhere) == len(in_a) + len(in_b)


def test_a_branch_administrator_cannot_open_another_branch_request(
        world, client):
    in_b = client.get("/api/v1/schedule-requests",
                      headers=world["headers"]["branch_admin_b"]).json()
    foreign_id = in_b[0]["id"]
    refused = impact_of(client, world["headers"]["branch_admin_a"],
                        foreign_id, expect=404)
    missing = impact_of(client, world["headers"]["branch_admin_a"],
                        "does-not-exist", expect=404)
    # Non-disclosing: another branch answers exactly like an unknown id.
    assert refused.json() == missing.json()


def test_another_tenant_sees_nothing_and_cannot_open_the_request(
        world, client, approval):
    queue = client.get("/api/v1/schedule-requests",
                       headers=world["headers"]["foreign_admin"])
    assert queue.status_code == 200, queue.text
    assert queue.json() == []
    refused = impact_of(client, world["headers"]["foreign_admin"],
                        approval["id"], expect=404)
    assert refused.status_code == 404


# ---------------------------------------------------------------------------
# A window that has already passed is recorded, and enforces nothing
# ---------------------------------------------------------------------------

def test_a_past_window_is_approved_as_a_record_and_enforces_nothing(
        world, client):
    filed = file_request(client, world["headers"]["doctor_one"], SCHED_ONE_A,
                         kind="sick_leave", start=PAST.isoformat(),
                         end=PAST.isoformat(), reason="was unwell that day")
    preview = impact_of(client, world["headers"]["branch_admin_a"],
                        filed["id"])
    assert preview["total"] == 1                      # the past BOOKED row
    assert preview["enforceable"] == {"enforceable": False, "from": "",
                                      "past_only": True}
    approved = client.post(
        f"/api/v1/schedule-requests/{filed['id']}/approve",
        json={"acknowledge_impact": 1, "reason": "recorded after the fact"},
        headers=world["headers"]["branch_admin_a"])
    assert approved.status_code == 200, approved.text
    request_row = approved.json()["request"]
    assert request_row["status"] == "approved"
    assert request_row["impact"]["enforcement"]["past_only"] is True
    # The block exists as history; it simply cannot stop a booking that already
    # happened (BR §13.7 — a change applies prospectively).
    assert approved.json()["block"]["status"] == "active"


# ---------------------------------------------------------------------------
# The audit trail
# ---------------------------------------------------------------------------

def test_the_audit_trail_holds_every_step_with_its_actor(world, client,
                                                         approval):
    with world["maker"]() as session:
        events = session.query(AuditEvent).filter(
            AuditEvent.organization_id == ORG,
            AuditEvent.action.in_(["schedule.request_submitted",
                                   "schedule.request_approved",
                                   "schedule.request_rejected",
                                   "schedule.request_withdrawn",
                                   "schedule.blocked"])).all()
    actions = {event.action for event in events}
    assert {"schedule.request_submitted", "schedule.request_approved",
            "schedule.request_rejected", "schedule.request_withdrawn",
            "schedule.blocked"} <= actions
    approved = [event for event in events
                if event.action == "schedule.request_approved"
                and event.target_id == approval["id"]]
    assert len(approved) == 1
    event = approved[0]
    assert event.actor_id == world["users"]["branch_admin_a"]
    assert event.actor_role == "branch_admin"
    assert event.branch_id == BRANCH_A
    assert event.reason == "approved by the clinic"
    # Before/after are both present, and only the after is a decision.
    assert event.before["status"] == "pending"
    assert event.after["status"] == "approved"
    # The submitted event names the doctor who asked.
    submitted = [row for row in events
                 if row.action == "schedule.request_submitted"
                 and row.target_id == approval["id"]]
    assert submitted[0].actor_id == world["users"]["doctor_one"]
