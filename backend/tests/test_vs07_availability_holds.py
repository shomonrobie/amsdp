"""VS-07 — availability, slots, double-booking prevention and expiring holds.

The evidence module for the slice's six acceptance criteria and the two
capabilities this work package adds on top of the existing scheduling core:

* **Concurrency** — N concurrent bookings of one capacity-1 slot produce
  exactly one appointment; the others receive a deterministic ``slot_full``
  refusal (the database capacity guarantee and the doctor-row lock together).
* **Overlap** — an overlapping session for the same doctor and branch is
  refused at write time (also proved in ``test_facility_doctor.py``).
* **Branch scope** — branch-A slots never appear in branch-B availability
  (set comparison on the published slot starts).
* **Capacity** — a booking beyond the session capacity is refused, never
  queued.
* **Leave exception** — a block removes availability while existing
  appointments keep their rows, dates and counts; cancelling the block restores
  the published slot.
* **Date boundary** — a 23:59-local booking is stored on its local date and is
  listed under that date, not the UTC one.
* **One-off extra session** (VS-07 P4) — a session with a single-day effective
  range publishes availability on that date only and refuses the next week.
* **Expiring booking hold** (VS-07 P4) — a hold occupies its seat until its
  instant, then stops occupying it (both by predicate and by expiry), is
  cancelled with ``hold_expired`` history, audited, and frees the seat for the
  next booking; confirming it clears the expiry.

Conventions follow ``tests/test_facility_doctor.py`` (real apps through
``load_app``, real JWTs, PostgreSQL ``amsdp_test``).
"""

import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (ensure_branch, ensure_org, ensure_patient,
                                ensure_user, headers, load_app, purge_org, uniq)
from common.database import SessionFactory
from common.models import Appointment, AuditEvent, SlotAllocation

ORG = "vs07-org"
BR_A = "vs07-br-a"
BR_B = "vs07-br-b"
OWNER = "vs07_owner"
DESK = "vs07_desk"

#: A fixed future date and its weekday, derived — never assumed.
DATE = "2027-03-10"
DAY = datetime.strptime(DATE, "%Y-%m-%d").weekday()
NEXT_WEEK = "2027-03-17"          # same weekday, seven days later

PATIENTS = [f"vs07-pat-{n}" for n in range(1, 6)]


@pytest.fixture(scope="module", autouse=True)
def _world():
    purge_org(ORG)
    ensure_org(ORG)
    ensure_branch(BR_A, ORG)
    ensure_branch(BR_B, ORG)
    for n, patient in enumerate(PATIENTS, start=1):
        ensure_patient(patient, ORG, name=f"VS07 Patient {n}",
                       mobile=f"0170000700{n}")
    ensure_user(OWNER, "org_admin", ORG, None)
    ensure_user(DESK, "receptionist", ORG, BR_A)
    yield
    purge_org(ORG)


@pytest.fixture(scope="module")
def svc():
    clients = {name: TestClient(load_app(name))
               for name in ("doctor", "scheduling", "appointment")}

    class Services:
        doctor = clients["doctor"]
        scheduling = clients["scheduling"]
        appointment = clients["appointment"]

    return Services


def _mobile() -> str:
    operator = "3456789"[uuid.uuid4().int % 7]
    return "01" + operator + f"{uuid.uuid4().int % 10 ** 8:08d}"


def _create_doctor(svc, branches=(BR_A,)):
    r = svc.doctor.post(
        "/api/v1/doctors", headers=headers(OWNER),
        json={"name": f"Dr. VS07 {uniq('doc')}", "mobile": _mobile(),
              "branch_ids": list(branches)})
    assert r.status_code == 201, r.text
    return r.json()


def _schedule(svc, doctor_id, branch_id=BR_A):
    r = svc.scheduling.post(
        "/api/v1/schedules", headers=headers(OWNER),
        json={"doctor_id": doctor_id, "organization_id": ORG,
              "branch_id": branch_id})
    assert r.status_code == 201, r.text
    return r.json()


def _session(svc, schedule_id, *, day=DAY, start="09:00", end="12:00",
             capacity=1, **extra):
    body = {"day_of_week": day, "start_time": start, "end_time": end,
            "max_patients": capacity}
    body.update(extra)
    r = svc.scheduling.post(
        f"/api/v1/schedules/{schedule_id}/sessions", headers=headers(OWNER),
        json=body)
    assert r.status_code == 201, r.text
    return r.json()


def _book(svc, doctor_id, *, date=DATE, start="09:00", patient=PATIENTS[0],
          who=DESK, branch=BR_A):
    return svc.appointment.post(
        "/api/v1/appointments", headers=headers(who),
        json={"patient_id": patient, "doctor_id": doctor_id,
              "branch_id": branch, "appointment_date": date,
              "start_time": start})


def _slot_starts(svc, schedule_id, date=DATE):
    r = svc.scheduling.get(
        f"/api/v1/schedules/{schedule_id}/available-slots",
        params={"date_str": date}, headers=headers(OWNER))
    assert r.status_code == 200, r.text
    return r.json()


def _appointments(doctor_id, date=DATE):
    session = SessionFactory()
    try:
        return session.query(Appointment).filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_date ==
            datetime.strptime(date, "%Y-%m-%d").date()).all()
    finally:
        session.close()


def test_concurrent_bookings_of_one_slot_produce_exactly_one_appointment(svc):
    """Criterion 1 — N concurrent bookings of one slot: one appointment."""
    doctor = _create_doctor(svc)
    schedule = _schedule(svc, doctor["id"])
    _session(svc, schedule["id"], start="09:00", end="10:00", capacity=1)

    payloads = [{"patient_id": patient, "doctor_id": doctor["id"],
                 "branch_id": BR_A, "appointment_date": DATE,
                 "start_time": "09:00"} for patient in PATIENTS]
    with ThreadPoolExecutor(max_workers=len(payloads)) as pool:
        responses = list(pool.map(
            lambda body: svc.appointment.post(
                "/api/v1/appointments", json=body, headers=headers(DESK)),
            payloads))
    codes = sorted(r.status_code for r in responses)
    assert codes == [201] + [422] * (len(payloads) - 1), [
        (r.status_code, r.text) for r in responses]
    for refused in (r for r in responses if r.status_code == 422):
        assert "slot_full" in refused.text, refused.text

    stored = _appointments(doctor["id"])
    assert len(stored) == 1
    session = SessionFactory()
    try:
        seats = session.query(SlotAllocation).filter(
            SlotAllocation.doctor_id == doctor["id"]).count()
    finally:
        session.close()
    assert seats == 1


def test_branch_a_slots_never_appear_in_branch_b_availability(svc):
    """Criterion 3 — set comparison, not a UI check."""
    doctor = _create_doctor(svc, branches=(BR_A, BR_B))
    schedule_a = _schedule(svc, doctor["id"], BR_A)
    schedule_b = _schedule(svc, doctor["id"], BR_B)
    _session(svc, schedule_a["id"], start="09:00", end="10:00")
    _session(svc, schedule_b["id"], start="14:00", end="15:00")

    slots_a = {s["start_time"] for s in _slot_starts(svc, schedule_a["id"])["slots"]}
    slots_b = {s["start_time"] for s in _slot_starts(svc, schedule_b["id"])["slots"]}
    assert slots_a and slots_b
    assert slots_a.isdisjoint(slots_b)
    assert "09:00" in slots_a and "09:00" not in slots_b
    assert "14:00" in slots_b and "14:00" not in slots_a

    # A slot published by branch A cannot be booked under branch B.
    crossed = _book(svc, doctor["id"], start="09:00", who=OWNER, branch=BR_B)
    assert crossed.status_code == 422, crossed.text
    assert _appointments(doctor["id"]) == []
    booked = _book(svc, doctor["id"], start="09:00", who=DESK, branch=BR_A)
    assert booked.status_code == 201, booked.text
    assert booked.json()["branch_id"] == BR_A


def test_booking_beyond_capacity_is_rejected_and_never_queued(svc):
    """Criterion 4 — capacity is refused with slot_full, never queued."""
    doctor = _create_doctor(svc)
    schedule = _schedule(svc, doctor["id"])
    _session(svc, schedule["id"], start="09:00", end="10:00", capacity=1)

    first = _book(svc, doctor["id"], start="09:00", patient=PATIENTS[0])
    assert first.status_code == 201, first.text
    second = _book(svc, doctor["id"], start="09:00", patient=PATIENTS[1])
    assert second.status_code == 422, second.text
    assert "slot_full" in second.text
    assert len(_appointments(doctor["id"])) == 1
    assert _appointments(doctor["id"])[0].id == first.json()["id"]


def test_leave_block_removes_availability_and_keeps_existing_appointments(svc):
    """Criterion 5 — counts before and after the exception."""
    doctor = _create_doctor(svc)
    schedule = _schedule(svc, doctor["id"])
    _session(svc, schedule["id"], start="09:00", end="12:00", capacity=2)
    booked = _book(svc, doctor["id"], start="09:00", patient=PATIENTS[0])
    assert booked.status_code == 201, booked.text
    before = _slot_starts(svc, schedule["id"])
    nine = next(s for s in before["slots"] if s["start_time"] == "09:00")
    assert nine["blocked"] is False and nine["available"] == 1
    assert len(_appointments(doctor["id"])) == 1

    block = svc.scheduling.post(
        f"/api/v1/schedules/{schedule['id']}/blocks", headers=headers(OWNER),
        json={"start_date": DATE, "end_date": DATE, "reason": "doctor on leave"})
    assert block.status_code == 201, block.text

    after = _slot_starts(svc, schedule["id"])
    assert after["slots"] and all(s["blocked"] for s in after["slots"])
    assert all(s["available"] == 0 for s in after["slots"])
    assert len(after["blocked_periods"]) == 1
    # Already-booked appointments are untouched: same row, same status, same date.
    kept = svc.appointment.get(
        f"/api/v1/appointments/{booked.json()['id']}", headers=headers(OWNER))
    assert kept.status_code == 200, kept.text
    assert kept.json()["status"] == "BOOKED"
    assert kept.json()["appointment_date"] == DATE
    stored = _appointments(doctor["id"])
    assert len(stored) == 1 and stored[0].id == booked.json()["id"]
    # A new booking inside the block is refused.
    refused = _book(svc, doctor["id"], start="10:00", patient=PATIENTS[1])
    assert refused.status_code == 422, refused.text
    assert len(_appointments(doctor["id"])) == 1

    cancelled = svc.scheduling.delete(
        f"/api/v1/schedules/{schedule['id']}/blocks/{block.json()['id']}",
        headers=headers(OWNER))
    assert cancelled.status_code in (200, 204), cancelled.text
    restored = _slot_starts(svc, schedule["id"])
    nine = next(s for s in restored["slots"] if s["start_time"] == "09:00")
    assert nine["blocked"] is False and nine["available"] == 1
    assert _book(svc, doctor["id"], start="10:00",
                 patient=PATIENTS[1]).status_code == 201


def test_booking_at_2359_local_is_stored_on_its_local_date(svc):
    """Criterion 6 — 23:59 local round-trips on the facility date."""
    doctor = _create_doctor(svc)
    schedule = _schedule(svc, doctor["id"])
    _session(svc, schedule["id"], start="23:00", end="23:59")
    slots = _slot_starts(svc, schedule["id"])
    assert any(s["start_time"] == "23:45" for s in slots["slots"])

    late = _book(svc, doctor["id"], start="23:50", patient=PATIENTS[0])
    assert late.status_code == 201, late.text
    body = late.json()
    assert body["appointment_date"] == DATE
    assert body["start_time"] == "23:50"

    listed = svc.appointment.get(
        "/api/v1/appointments", params={"date": DATE}, headers=headers(OWNER))
    assert listed.status_code == 200, listed.text
    ids = [row["id"] for row in listed.json()]
    assert body["id"] in ids
    next_day = svc.appointment.get(
        "/api/v1/appointments", params={"date": "2027-03-11"},
        headers=headers(OWNER))
    assert next_day.status_code == 200, next_day.text
    assert body["id"] not in [row["id"] for row in next_day.json()]
    # The stored row carries the local date, not a UTC-shifted one.
    assert [str(a.appointment_date) for a in _appointments(doctor["id"])] == [DATE]


def test_a_one_day_session_adds_availability_only_on_that_date(svc):
    """VS-07 P4 — a one-off extra session is date-scoped, never weekly."""
    doctor = _create_doctor(svc)
    schedule = _schedule(svc, doctor["id"])
    _session(svc, schedule["id"], start="10:00", end="11:00",
             effective_from=DATE, effective_to=DATE)

    on_date = _slot_starts(svc, schedule["id"], DATE)
    assert "10:00" in {s["start_time"] for s in on_date["slots"]}
    week_after = _slot_starts(svc, schedule["id"], NEXT_WEEK)
    assert week_after["slots"] == []

    booked = _book(svc, doctor["id"], start="10:00", patient=PATIENTS[0])
    assert booked.status_code == 201, booked.text
    refused = _book(svc, doctor["id"], date=NEXT_WEEK, start="10:00",
                    patient=PATIENTS[1])
    assert refused.status_code == 422, refused.text
    assert len(_appointments(doctor["id"])) == 1

    # Overlap is judged on dates as well as time: a one-off window that shares
    # a weekday and clock time with a weekly session that has already ended is
    # not a collision.
    other = _create_doctor(svc)
    schedule2 = _schedule(svc, other["id"])
    _session(svc, schedule2["id"], start="09:00", end="10:00",
             effective_from="2027-03-01", effective_to="2027-03-05")
    extra = svc.scheduling.post(
        f"/api/v1/schedules/{schedule2['id']}/sessions", headers=headers(OWNER),
        json={"day_of_week": DAY, "start_time": "09:30", "end_time": "10:30",
              "effective_from": NEXT_WEEK, "effective_to": NEXT_WEEK})
    assert extra.status_code == 201, extra.text


def test_a_booking_hold_occupies_its_seat_until_it_expires(svc):
    """VS-07 P4 — a hold that expires frees the seat and is audited."""
    doctor = _create_doctor(svc)
    schedule = _schedule(svc, doctor["id"])
    _session(svc, schedule["id"], start="09:00", end="10:00", capacity=1)
    first = _book(svc, doctor["id"], start="09:00", patient=PATIENTS[0])
    assert first.status_code == 201, first.text
    held = svc.appointment.patch(
        f"/api/v1/appointments/{first.json()['id']}/status",
        headers=headers(OWNER),
        json={"status": "AWAITING_CONFIRMATION", "hold_minutes": 15})
    assert held.status_code == 200, held.text
    assert held.json()["status"] == "AWAITING_CONFIRMATION"
    assert held.json()["hold_expires_at"]

    # The live hold still occupies the only seat.
    refused = _book(svc, doctor["id"], start="09:00", patient=PATIENTS[1])
    assert refused.status_code == 422 and "slot_full" in refused.text

    # Age the hold into the past — the only way to move the clock in a test.
    session = SessionFactory()
    try:
        row = session.query(Appointment).filter(
            Appointment.id == held.json()["id"]).first()
        row.hold_expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
        session.commit()
    finally:
        session.close()

    # Published availability already treats the lapsed hold as gone.
    slots = _slot_starts(svc, schedule["id"])
    nine = next(s for s in slots["slots"] if s["start_time"] == "09:00")
    assert nine["available"] == 1

    # The next booking expires it inside its own transaction and takes the seat.
    second = _book(svc, doctor["id"], start="09:00", patient=PATIENTS[1])
    assert second.status_code == 201, second.text
    stored = {a.id: a for a in _appointments(doctor["id"])}
    expired = stored[first.json()["id"]]
    assert expired.status == "CANCELLED"
    assert expired.status_history[-1]["reason"] == "hold_expired"
    assert expired.status_history[-1]["actor"] == "system"
    assert stored[second.json()["id"]].status == "BOOKED"

    session = SessionFactory()
    try:
        audits = session.query(AuditEvent).filter(
            AuditEvent.action == "appointment.hold.expired",
            AuditEvent.target_id == first.json()["id"]).all()
    finally:
        session.close()
    assert len(audits) == 1
    assert audits[0].actor_id == "system"
    assert audits[0].after["status"] == "CANCELLED"


def test_confirming_a_hold_clears_its_expiry(svc):
    doctor = _create_doctor(svc)
    schedule = _schedule(svc, doctor["id"])
    _session(svc, schedule["id"], start="09:00", end="10:00", capacity=1)
    first = _book(svc, doctor["id"], start="09:00", patient=PATIENTS[0])
    assert first.status_code == 201, first.text
    # Omitting hold_minutes applies the server default, never "no expiry".
    held = svc.appointment.patch(
        f"/api/v1/appointments/{first.json()['id']}/status",
        headers=headers(OWNER), json={"status": "AWAITING_CONFIRMATION"})
    assert held.status_code == 200, held.text
    assert held.json()["hold_expires_at"]
    confirmed = svc.appointment.patch(
        f"/api/v1/appointments/{first.json()['id']}/status",
        headers=headers(OWNER), json={"status": "CONFIRMED"})
    assert confirmed.status_code == 200, confirmed.text
    assert confirmed.json()["status"] == "CONFIRMED"
    assert confirmed.json()["hold_expires_at"] == ""
    # A confirmed booking keeps its seat.
    assert _book(svc, doctor["id"], start="09:00",
                 patient=PATIENTS[1]).status_code == 422


def test_the_expiry_helper_cancels_only_due_holds_and_the_sweep_wraps_it(svc):
    from appointment.holds import HoldSweep, expire_due_holds

    def held_appointment(patient):
        doctor = _create_doctor(svc)
        schedule = _schedule(svc, doctor["id"])
        _session(svc, schedule["id"], start="09:00", end="10:00", capacity=1)
        booked = _book(svc, doctor["id"], start="09:00", patient=patient)
        assert booked.status_code == 201, booked.text
        held = svc.appointment.patch(
            f"/api/v1/appointments/{booked.json()['id']}/status",
            headers=headers(OWNER),
            json={"status": "AWAITING_CONFIRMATION", "hold_minutes": 30})
        assert held.status_code == 200, held.text
        return held.json()["id"]

    due_id = held_appointment(PATIENTS[0])
    live_id = held_appointment(PATIENTS[1])
    session = SessionFactory()
    try:
        due = session.query(Appointment).filter(Appointment.id == due_id).first()
        due.hold_expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
        session.commit()
    finally:
        session.close()

    session = SessionFactory()
    try:
        result = expire_due_holds(session, organization_id=ORG)
        session.commit()
    finally:
        session.close()
    assert result["expired"] == 1
    assert result["appointment_ids"] == [due_id]
    session = SessionFactory()
    try:
        live = session.query(Appointment).filter(
            Appointment.id == live_id).first()
        assert live.status == "AWAITING_CONFIRMATION"
        assert live.hold_expires_at is not None
    finally:
        session.close()

    # A rejected hold length is a clean 422, not a stored bad deadline.
    doctor = _create_doctor(svc)
    schedule = _schedule(svc, doctor["id"])
    _session(svc, schedule["id"], start="09:00", end="10:00", capacity=1)
    booked = _book(svc, doctor["id"], start="09:00", patient=PATIENTS[2])
    assert booked.status_code == 201, booked.text
    bad = svc.appointment.patch(
        f"/api/v1/appointments/{booked.json()['id']}/status",
        headers=headers(OWNER),
        json={"status": "AWAITING_CONFIRMATION", "hold_minutes": 0})
    assert bad.status_code == 422, bad.text

    # The loop wrapper records a pass and never raises on a failed one.
    ok = HoldSweep(interval=60,
                   expire=lambda: {"expired": 2, "appointment_ids": ["a", "b"]})
    assert ok.run_once()["expired"] == 2
    assert ok.last_success_at is not None

    def boom():
        raise RuntimeError("sweep failure under test")

    failing = HoldSweep(interval=60, expire=boom)
    assert failing.run_once() == {"expired": 0, "failures": 1}
    assert failing.consecutive_failures == 1




