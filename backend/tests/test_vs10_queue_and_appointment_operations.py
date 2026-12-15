"""VS-10 — reception and assistant appointment operations.

Evidence for the slice's six criteria on the real appointment and queuing
services against PostgreSQL ``amsdp_test``:

1. illegal transitions are rejected and audited;
2. queue order/tokens are deterministic under concurrent check-ins;
3. two staff checking in the same appointment concurrently produce one entry;
4. a branch-scoped receptionist cannot check in at another branch (404 + denial);
5. a doctor assistant cannot advance another doctor's queue;
6. cancellation frees the seat once and is idempotent on repeat.
"""

import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from amsdp_test_support import (db_session, ensure_all_day_session,
                                ensure_branch, ensure_doctor, ensure_org,
                                ensure_patient, ensure_schedule, ensure_user,
                                headers, load_app, purge_org)
from common.models import (Appointment, AuditEvent, QueueEntry,
                           SlotAllocation, StaffDoctorAssignment)

ORG = "vs10-org"
BR = "vs10-br"
BR2 = "vs10-br2"
DOC = "vs10-doc"
DOC2 = "vs10-doc2"
PAT1 = "vs10-pat1"
PAT2 = "vs10-pat2"
PAT3 = "vs10-pat3"
PAT4 = "vs10-pat4"
RECP = "vs10_recp"
RECP2 = "vs10_recp2"
ADM = "vs10_adm"
ASSIST = "vs10_assist"
DATE = "2031-06-10"
DATE2 = "2031-06-11"


def _assign(username: str, doctor_id: str) -> None:
    with db_session() as s:
        user_id = s.execute(
            text("select id from staff_users where username = :u"),
            {"u": username}).scalar()
        s.query(StaffDoctorAssignment).filter(
            StaffDoctorAssignment.staff_user_id == user_id).delete(
            synchronize_session=False)
        s.add(StaffDoctorAssignment(
            id=f"vs10-assign-{username}", staff_user_id=user_id,
            doctor_id=doctor_id, organization_id=ORG, status="active"))
        s.commit()


def _user_id(username: str) -> str:
    with db_session() as s:
        return s.execute(
            text("select id from staff_users where username = :u"),
            {"u": username}).scalar()


@pytest.fixture(scope="module")
def clients():
    class Services:
        appointment = TestClient(load_app("appointment"))
        queue = TestClient(load_app("queuing"))
    return Services()


@pytest.fixture(autouse=True)
def _world(clients):
    purge_org(ORG)
    ensure_org(ORG)
    ensure_branch(BR, ORG)
    ensure_branch(BR2, ORG)
    ensure_doctor(DOC, ORG, name="Dr. VS10 A", mobile="01780000001")
    ensure_doctor(DOC2, ORG, name="Dr. VS10 B", mobile="01780000002")
    for patient, mobile in ((PAT1, "01781111111"), (PAT2, "01782222222"),
                            (PAT3, "01783333333"), (PAT4, "01784444444")):
        ensure_patient(patient, ORG, name=patient, mobile=mobile)
    ensure_user(RECP, "receptionist", ORG, BR)
    ensure_user(RECP2, "receptionist", ORG, BR2)
    ensure_user(ADM, "org_admin", ORG, None)
    ensure_user(ASSIST, "doctor_assistant", ORG, BR)
    _assign(ASSIST, DOC)
    for doctor in (DOC, DOC2):
        ensure_schedule(doctor, ORG, BR, day_of_week=None, start="09:00",
                        end="17:00", duration=30, capacity=1)
        ensure_all_day_session(doctor, ORG, BR, duration=30, capacity=1)
    yield
    purge_org(ORG)


def _book_confirmed(clients, *, patient=PAT1, doctor=DOC, start="09:00",
                    day=DATE):
    r = clients.appointment.post(
        "/api/v1/appointments", headers=headers(RECP), json={
            "patient_id": patient, "doctor_id": doctor, "branch_id": BR,
            "appointment_date": day, "start_time": start})
    assert r.status_code == 201, r.text
    appt_id = r.json()["id"]
    r = clients.appointment.patch(
        f"/api/v1/appointments/{appt_id}/status", headers=headers(RECP),
        json={"status": "CONFIRMED"})
    assert r.status_code == 200, r.text
    return appt_id


def _audit_rows(action: str):
    with db_session() as s:
        return [dict(actor_id=a.actor_id, target_id=a.target_id,
                     after=a.after or {})
                for a in s.query(AuditEvent).filter(
                    AuditEvent.organization_id == ORG,
                    AuditEvent.action == action).all()]


def _wait_audit(action: str, timeout=3.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        rows = _audit_rows(action)
        if rows:
            return rows
        time.sleep(0.05)
    return []


def _entries_for(appointment_id: str):
    with db_session() as s:
        return s.query(QueueEntry).filter(
            QueueEntry.appointment_id == appointment_id).all()


def test_illegal_transition_is_rejected_server_side_and_audited(clients):
    appt_id = _book_confirmed(clients)
    r = clients.queue.post(
        "/api/v1/queue/check-in", headers=headers(RECP),
        json={"appointment_id": appt_id})
    assert r.status_code == 201, r.text
    entry_id = r.json()["id"]
    # waiting -> complete_consultation is not in the permitted table.  The
    # organization administrator passes the permission gate first, so the
    # refusal is the transition rule itself (422), not a missing capability.
    r = clients.queue.patch(
        f"/api/v1/queue/{entry_id}", headers=headers(ADM),
        json={"action": "complete_consultation", "reason": "illegal"})
    assert r.status_code == 422, r.text
    with db_session() as s:
        entry = s.query(QueueEntry).filter(QueueEntry.id == entry_id).one()
        assert entry.status == "waiting"
    denied = _wait_audit("request.denied")
    assert any(row["actor_id"] == _user_id(ADM) for row in denied)

    # The appointment service refuses BOOKED -> COMPLETED as well.
    booked = clients.appointment.post(
        "/api/v1/appointments", headers=headers(RECP), json={
            "patient_id": PAT2, "doctor_id": DOC, "branch_id": BR,
            "appointment_date": DATE, "start_time": "10:00"})
    assert booked.status_code == 201, booked.text
    r = clients.appointment.patch(
        f"/api/v1/appointments/{booked.json()['id']}/status",
        headers=headers(RECP), json={"status": "COMPLETED"})
    assert r.status_code == 422, r.text


def test_concurrent_check_in_of_different_appointments_is_deterministic(
        clients):
    def one_round(day, start_a, start_b):
        a = _book_confirmed(clients, patient=PAT1, start=start_a, day=day)
        b = _book_confirmed(clients, patient=PAT2, start=start_b, day=day)
        h1, h2 = headers(RECP), headers(ADM)
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(
                lambda pair: clients.queue.post(
                    "/api/v1/queue/check-in", headers=pair[0],
                    json={"appointment_id": pair[1]}),
                [(h1, a), (h2, b)]))
        assert sorted(r.status_code for r in responses) == [201, 201], [
            (r.status_code, r.text) for r in responses]
        entries = [e for e in (_entries_for(a) + _entries_for(b)) if e]
        assert sorted(e.position for e in entries) == [1, 2]
        assert len({e.token for e in entries}) == 2
        return sorted((e.position, e.token) for e in entries)

    first = one_round(DATE, "09:00", "09:30")
    second = one_round(DATE2, "09:00", "09:30")
    assert first[0][0] == 1 and second[0][0] == 1
    assert first[1][0] == 2 and second[1][0] == 2
    r = clients.queue.get(
        "/api/v1/queue", params={"doctor_id": DOC, "date": DATE},
        headers=headers(RECP))
    assert r.status_code == 200, r.text
    payload = r.json()["entries"]
    assert len(payload) == 2
    assert payload[0]["position"] < payload[1]["position"]


def test_two_staff_concurrently_checking_in_same_appointment_make_one_entry(
        clients):
    appt_id = _book_confirmed(clients)
    h1, h2 = headers(RECP), headers(ADM)
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(
            lambda h: clients.queue.post(
                "/api/v1/queue/check-in", headers=h,
                json={"appointment_id": appt_id}),
            [h1, h2]))
    assert sorted(r.status_code for r in responses) == [201, 422], [
        (r.status_code, r.text) for r in responses]
    assert len(_entries_for(appt_id)) == 1
    with db_session() as s:
        appt = s.query(Appointment).filter(Appointment.id == appt_id).one()
        assert appt.status == "IN_QUEUE"

    # Independent database guarantee: a second active row for the same
    # appointment is refused even when the application check is bypassed.
    other = _book_confirmed(clients, patient=PAT2, start="09:30")
    with db_session() as s:
        s.add(QueueEntry(
            id=str(uuid.uuid4()), organization_id=ORG, branch_id=BR,
            doctor_id=DOC, date=date.fromisoformat(DATE), position=9,
            token="T-DUP-009", patient_id=PAT2, appointment_id=other,
            entry_source="appointment", status="waiting"))
        s.commit()
    with pytest.raises(IntegrityError):
        with db_session() as s:
            s.add(QueueEntry(
                id=str(uuid.uuid4()), organization_id=ORG, branch_id=BR,
                doctor_id=DOC, date=date.fromisoformat(DATE), position=10,
                token="T-DUP-010", patient_id=PAT2, appointment_id=other,
                entry_source="appointment", status="waiting"))
            s.commit()
        s.rollback()


def test_branch_receptionist_cannot_check_in_at_another_branch(clients):
    appt_id = _book_confirmed(clients, doctor=DOC)
    r = clients.queue.post(
        "/api/v1/queue/check-in", headers=headers(RECP2),
        json={"appointment_id": appt_id})
    assert r.status_code == 404, r.text
    assert _entries_for(appt_id) == []
    with db_session() as s:
        appt = s.query(Appointment).filter(Appointment.id == appt_id).one()
        assert appt.status == "CONFIRMED"
    denied = _wait_audit("request.denied")
    assert any(row["actor_id"] == _user_id(RECP2) for row in denied)


def test_doctor_assistant_cannot_advance_another_doctors_queue(clients):
    own_appt = _book_confirmed(clients, patient=PAT1, doctor=DOC, start="09:00")
    other_appt = _book_confirmed(clients, patient=PAT2, doctor=DOC2,
                                 start="09:00")
    r = clients.queue.post(
        "/api/v1/queue/check-in", headers=headers(RECP),
        json={"appointment_id": other_appt})
    assert r.status_code == 201, r.text
    other_entry = r.json()["id"]
    r = clients.queue.post(
        f"/api/v1/queue/{other_entry}/missed-turn", headers=headers(ASSIST),
        json={"reason": "not my doctor"})
    assert r.status_code == 404, r.text
    with db_session() as s:
        entry = s.query(QueueEntry).filter(
            QueueEntry.id == other_entry).one()
        assert entry.status == "waiting"
    # The same assistant may check in its own doctor's appointment.
    r = clients.queue.post(
        "/api/v1/queue/check-in", headers=headers(ASSIST),
        json={"appointment_id": own_appt})
    assert r.status_code == 201, r.text
    assert len(_entries_for(own_appt)) == 1


def test_cancellation_frees_the_seat_once_and_repeating_is_idempotent(clients):
    appt_id = _book_confirmed(clients, patient=PAT1, start="09:00")
    with db_session() as s:
        assert s.query(SlotAllocation).filter(
            SlotAllocation.appointment_id == appt_id).count() == 1
    body = {"reason": "patient requested"}
    r = clients.appointment.post(
        f"/api/v1/appointments/{appt_id}/cancel",
        headers=headers(RECP), json=body)
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "CANCELLED"
    with db_session() as s:
        assert s.query(SlotAllocation).filter(
            SlotAllocation.appointment_id == appt_id).count() == 0
    changes = [row for row in _audit_rows("appointment.status_change")
               if row["target_id"] == appt_id
               and row["after"].get("status") == "CANCELLED"]
    assert len(changes) == 1

    r = clients.appointment.post(
        f"/api/v1/appointments/{appt_id}/cancel",
        headers=headers(RECP), json=body)
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "CANCELLED"
    with db_session() as s:
        assert s.query(SlotAllocation).filter(
            SlotAllocation.appointment_id == appt_id).count() == 0
        assert s.query(Appointment).filter(
            Appointment.id == appt_id).count() == 1
    changes = [row for row in _audit_rows("appointment.status_change")
               if row["target_id"] == appt_id
               and row["after"].get("status") == "CANCELLED"]
    assert len(changes) == 1

    # The freed slot is bookable again, while the cancelled row is preserved.
    r = clients.appointment.post(
        "/api/v1/appointments", headers=headers(RECP), json={
            "patient_id": PAT2, "doctor_id": DOC, "branch_id": BR,
            "appointment_date": DATE, "start_time": "09:00"})
    assert r.status_code == 201, r.text
    with db_session() as s:
        assert s.query(Appointment).filter(
            Appointment.id == appt_id).one().status == "CANCELLED"

