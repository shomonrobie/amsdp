"""Authoritative slot availability — shared by scheduling and patient self-service.

VS-09 requires patient discovery to read *VS-07's authoritative slots* rather
than a second approximation.  The calculation was embedded in
``scheduling.main.get_available_slots``; it now lives here so the staff
availability route and the patient-plane availability route cannot disagree
about what is free, what is blocked, or how a lapsed hold is treated.

Pure read logic: the caller resolves and authorises the schedule first.
"""

from datetime import datetime, timezone

from sqlalchemy import func, or_

from .config import get_queue_config, reserved_for_capacity
from .models import Appointment, ScheduleBlock
from .schedule_blocks import first_covering, window_label
from .slots import slot_starts, templates_for_date

#: Statuses that occupy a slot (BR §23.7).  One definition, so the availability
#: read and the appointment write path cannot disagree about what "booked" means.
ACTIVE_BOOKING_STATUSES = ("BOOKED", "AWAITING_CONFIRMATION", "CONFIRMED",
                           "CHECKED_IN", "IN_QUEUE")

HOLD_STATUS = "AWAITING_CONFIRMATION"


def schedule_availability(session, *, schedule, target, organization=None) -> dict:
    """The availability payload for one schedule on one calendar day.

    Mirrors the pre-existing ``get_available_slots`` response exactly: the same
    weekday/effective-date filter, the same occupancy buckets, the same walk-in
    reserve arithmetic, the same blocked-period treatment and the same
    lapsed-hold exclusion.  The caller owns tenant/branch/doctor/role checks.
    """
    qcfg = get_queue_config(organization.config if organization else None)
    payload = {
        "date": target.isoformat() if hasattr(target, "isoformat") else str(target),
        "schedule_id": schedule.id,
        "doctor_id": schedule.doctor_id,
        "appointment_model": schedule.appointment_model,
        "walk_in_reserve_mode": qcfg["walk_in_reserve_mode"],
        "walk_in_reserve_value": qcfg["walk_in_reserve_value"],
        # MP-16: present on every answer, including the early returns below,
        # so a client never has to branch on whether the key exists.
        "blocked_periods": [],
        "blocked_slot_count": 0,
        "slots": [],
    }
    if (schedule.status or "active").lower() != "active":
        return payload
    if schedule.effective_from and target < schedule.effective_from:
        return payload
    if schedule.effective_to and target > schedule.effective_to:
        return payload

    # VS-07: a booking hold whose instant has passed no longer occupies a seat,
    # even before the expiry sweep has moved its row to CANCELLED.
    now_utc = datetime.now(timezone.utc)
    occupancy = session.query(Appointment.start_time, func.count()).filter(
        Appointment.doctor_id == schedule.doctor_id,
        Appointment.appointment_date == target,
        Appointment.status.in_(ACTIVE_BOOKING_STATUSES),
        or_(Appointment.status != HOLD_STATUS,
            Appointment.hold_expires_at.is_(None),
            Appointment.hold_expires_at > now_utc),
        Appointment.start_time.isnot(None)).group_by(Appointment.start_time).all()
    occupancy = [(row[0], row[1]) for row in occupancy if row[0]]

    # MP-16 / BR §15: a blocked period is read per doctor, not per schedule.
    blocks = session.query(ScheduleBlock).filter(
        ScheduleBlock.organization_id == schedule.organization_id,
        ScheduleBlock.doctor_id == schedule.doctor_id,
        ScheduleBlock.status == "active",
        ScheduleBlock.start_date <= target,
        ScheduleBlock.end_date >= target).all()

    def _booked_between(window_start, window_end):
        return sum(count for start, count in occupancy
                   if window_start <= start < window_end)

    slots = []
    blocked_slots = 0
    for t in templates_for_date(schedule.slot_templates or [], target):
        maxp = t["max_patients"]
        for st, et in slot_starts(t):
            booked = _booked_between(st, et)
            reserved = 0
            if qcfg["walk_in_reserve_value"] > 0 and maxp:
                reserved = reserved_for_capacity(
                    maxp, organization.config if organization else None)
            unreserved_capacity = max(maxp - reserved, 0)
            blocked = first_covering(blocks, target, st, et) is not None
            if blocked:
                blocked_slots += 1
            slots.append({
                "start_time": st,
                "end_time": et,
                "max_patients": maxp,
                "booked": booked,
                "reserved_walkin": reserved,
                "unreserved_capacity": unreserved_capacity,
                # A blocked slot is published with zero availability rather
                # than removed: the grid must show *why* the hour is gone,
                # and the slot boundary stays the one the write path uses.
                "blocked": blocked,
                "available": 0 if blocked else max(maxp - booked, 0),
                "available_unreserved": (0 if blocked
                                         else max(unreserved_capacity - booked, 0)),
            })
    payload["slots"] = slots
    payload["blocked_periods"] = [
        {"block_id": b.id,
         "start_time": b.start_time or "",
         "end_time": b.end_time or "",
         "whole_day": not (b.start_time or b.end_time),
         "window_label": window_label(b.start_time, b.end_time)}
        for b in blocks
    ]
    payload["blocked_slot_count"] = blocked_slots
    return payload
