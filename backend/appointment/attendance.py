"""Late arrival and potential no-show — BR §20, §21 (MP-14).

What the approved rule says
---------------------------
BR §20 (no-show):

1. the facility configures a **grace period**;
2. after the scheduled time plus grace the system **may flag a potential
   no-show**;
3. it **must not** automatically assert that the patient failed to attend;
4. **authorised staff confirms ``NO_SHOW``**;
5. staff may correct the flag if the patient arrived or was present;
6. record actor, timestamp and reason;
7. a no-show does not delete appointment or queue history.

BR §21 (late arrival): the grace is facility-configurable, the system *indicates*
lateness, lateness never cancels or marks a no-show on its own, and an authorised
staff member decides what happens next. §21.6: with no grace configured, use zero
minutes for the late indicator.

What this module therefore is — and is not
------------------------------------------
It **computes an indication**. It contains no write path, no status change and no
scheduler: nothing here can move an appointment to ``NO_SHOW``, and no code path
in this service does so except an authorised staff request through
``POST /appointments/{id}/no-show`` (BR §20.4). The flag is derived from stored
facts and a caller-supplied "now", so it is testable at any boundary minute
without a clock, and it cannot drift from what the record says.

"Correcting the flag" (§20.5) needs no stored field, because the flag is not
stored: when the patient arrives the appointment is checked in, and the computed
indication stops applying. That is the correction, and it is already audited.
"""

from datetime import datetime, time as _time

#: Statuses in which "the patient has not arrived yet" is a meaningful question.
#: A checked-in or queued patient is present; a terminal record is closed.
AWAITING_ARRIVAL_STATUSES = ("BOOKED", "CONFIRMED", "AWAITING_CONFIRMATION")

#: The refusal when staff try to confirm a no-show before the grace has elapsed.
TOO_EARLY_PREFIX = "no_show_too_early"


def parse_hhmm(text):
    """``"HH:MM"`` as a :class:`datetime.time`; ``None`` when unreadable."""
    if not text:
        return None
    try:
        hour, minute = str(text).strip()[:5].split(":")
        return _time(int(hour), int(minute))
    except (TypeError, ValueError):
        return None


def scheduled_at(appointment_date, start_time):
    """The scheduled local instant, or ``None`` when it cannot be derived."""
    clock = parse_hhmm(start_time)
    if appointment_date is None or clock is None:
        return None
    try:
        return datetime.combine(appointment_date, clock)
    except (TypeError, ValueError):
        return None


def evaluate(*, status: str, appointment_date, start_time, now: datetime,
             no_show_grace_minutes: int, late_grace_minutes: int) -> dict:
    """The indication for one appointment at *now* (BR §20.2, §20.3, §21.2).

    Returns a dict, never raises:

        {"applicable": bool, "scheduled_at": iso|None, "minutes_overdue": int,
         "late": bool, "potential_no_show": bool,
         "no_show_grace_minutes": int, "late_grace_minutes": int}

    ``applicable`` is false when the question does not apply — a closed record, a
    patient already present, or an appointment with no derivable start time (an
    outside-session acceptance has no published slot to be late for).  In that
    case every other field is zero/False rather than a guess.

    ``potential_no_show`` is named exactly as BR §20.2 names it: *potential*. It
    is an indication that the patient has not arrived by the deadline, not a fact
    about the patient, and the caller may not present it as one (BR §20.3).
    """
    grace = max(int(no_show_grace_minutes or 0), 0)
    late_grace = max(int(late_grace_minutes or 0), 0)
    empty = {"applicable": False, "scheduled_at": None, "minutes_overdue": 0,
             "late": False, "potential_no_show": False,
             "no_show_grace_minutes": grace,
             "late_grace_minutes": late_grace}
    if status not in AWAITING_ARRIVAL_STATUSES:
        return empty
    moment = scheduled_at(appointment_date, start_time)
    if moment is None or now is None:
        return empty
    # Compare like with like: ``operational_now`` returns a tz-aware facility-local
    # instant and ``moment`` is naive-local, so the zone is dropped on both sides
    # rather than silently subtracting a UTC clock from a Dhaka wall clock.
    reference = now.replace(tzinfo=None) if now.tzinfo is not None else now
    overdue = int((reference - moment).total_seconds() // 60)
    if overdue < 0:
        # The appointment has not started yet: there is nothing to be late for and
        # nothing to flag.  (Clamping to zero alone would make a zero late-grace
        # report "late" before the appointment even began.)
        return dict(empty, applicable=True,
                    scheduled_at=moment.strftime("%Y-%m-%d %H:%M"))
    return {"applicable": True,
            "scheduled_at": moment.strftime("%Y-%m-%d %H:%M"),
            "minutes_overdue": overdue,
            "late": overdue >= late_grace,
            "potential_no_show": overdue >= grace,
            "no_show_grace_minutes": grace,
            "late_grace_minutes": late_grace}


def inapplicable_reason(*, status: str, appointment_date, start_time) -> str:
    """Why the question does not apply: ``closed``, ``present`` or ``no_slot``."""
    if status not in AWAITING_ARRIVAL_STATUSES:
        if status in ("CHECKED_IN", "IN_QUEUE", "IN_CONSULTATION"):
            return "present"
        return "closed"
    if scheduled_at(appointment_date, start_time) is None:
        return "no_slot"
    return ""


def too_early_message(grace_minutes: int, minutes_overdue: int) -> str:
    """BR §20.2/§20.4 clarity: say why, and what may be done instead."""
    remaining = max(int(grace_minutes) - int(minutes_overdue), 0)
    return (f"{TOO_EARLY_PREFIX}: the no-show grace period of {grace_minutes} "
            f"minute(s) after the scheduled time has not elapsed "
            f"({minutes_overdue} minute(s) past it, {remaining} to go) — the "
            "system may only flag a potential no-show, never assert one, so "
            "confirm later or cancel the appointment with a reason")


def not_applicable_message(reason: str) -> str:
    """Why the question does not apply, in the words a receptionist needs."""
    return {
        "closed": "no_show_not_applicable: this appointment is closed — its "
                  "history is kept and nothing is changed",
        "present": "no_show_not_applicable: the patient is already checked in — "
                   "a no-show cannot be recorded for a present patient",
        "no_slot": "no_show_not_applicable: this appointment has no scheduled "
                   "time (it was accepted outside the published hours), so "
                   "there is no grace period to measure",
    }.get(reason, "no_show_not_applicable: the no-show question does not apply "
                  "to this appointment")
