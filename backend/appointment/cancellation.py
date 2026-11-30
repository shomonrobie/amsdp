"""Cancellation deadline policy — BR §19 (MP-15).

What the approved rule says
---------------------------
1. cancellation policy is configurable within platform limits;
2. support configurable **deadlines/restrictions** and **exceptional
   cancellation permissions**;
3. routine cancellation requires cancellation permission;
4. **late/exceptional** cancellation may require **higher permission** according
   to facility configuration;
5. capture a reason (patient requested, doctor unavailable, facility closed,
   duplicate booking, other);
6. preserve the cancelled appointment and its history;
7. cancellation does not erase token or queue audit history;
8. **if no facility deadline is configured, an authorised staff member may cancel
   at any time, with reason and audit entry.**

What this module is
-------------------
The deadline arithmetic, and nothing else. It decides two things — *is this
cancellation late?* and *does it therefore need the elevated capability?* — and it
carries the refusal sentence. It writes nothing: the audited status transition
that performs the cancellation is the one already in ``main.py``, so BR §19.6–§19.7
(history preserved, token and queue history untouched) hold because the existing
path is reused rather than re-implemented.

BR §19.8 is why ``cutoff_minutes = 0`` is the default: a facility that has
configured nothing keeps cancelling exactly as it did before this release, and the
"higher permission" of §19.4 only ever applies where a deadline exists **and** the
cancellation falls inside it.
"""

from datetime import datetime

# The service is copied into its image *flat* (``/app``) and started as
# ``uvicorn main:app``, so inside the container this module is top-level and the
# relative form cannot resolve; the suite imports it as ``appointment.cancellation``
# and the absolute form cannot. Keep both, exactly as ``main.py:41`` and
# ``reports.py:84`` do. Without the fallback the package import passed and the
# image died at startup: ``ImportError: attempted relative import with no known
# parent package`` (F-5a deployment, 2026-11-30).
try:
    from .attendance import parse_hhmm
except ImportError:  # pragma: no cover — top-level module execution
    from attendance import parse_hhmm  # type: ignore

#: BR §19.4 — the elevated capability a *late* cancellation needs.  It is a new
#: name but not a new kind of authority: the administrative roles hold
#: ``appointment.*`` and therefore hold it, while a receptionist (who cancels
#: routinely under §19.3) does not.  Whether a facility may delegate it to a named
#: receptionist is **O-W5.4-1**, not assumed.
LATE_CANCELLATION_CAPABILITY = "appointment.cancel_late"

#: The refusal prefix, so the browser can map it like the others.
LATE_PREFIX = "late_cancellation"


def starts_at(appointment_date, start_time):
    """The scheduled local instant, or ``None`` when it cannot be derived."""
    clock = parse_hhmm(start_time)
    if appointment_date is None or clock is None:
        return None
    try:
        return datetime.combine(appointment_date, clock)
    except (TypeError, ValueError):
        return None


def evaluate(*, appointment_date, start_time, now: datetime,
             cutoff_minutes: int) -> dict:
    """Is this cancellation inside the facility's deadline? (BR §19.2, §19.4, §19.8)

    Returns a dict, never raises:

        {"deadline_applies": bool, "late": bool, "minutes_to_start": int|None,
         "cutoff_minutes": int, "reason": str}

    ``deadline_applies`` is false when no deadline is configured (§19.8: cancel at
    any time) and when no start time can be derived — an outside-session
    acceptance has no published slot, and inventing a deadline for it would refuse
    cancellations the rule never refused.  ``late`` is true only when a deadline
    applies and the start is nearer than it; a start in the past is late too, which
    is the case the deadline exists for.
    """
    cutoff = max(int(cutoff_minutes or 0), 0)
    base = {"deadline_applies": False, "late": False, "minutes_to_start": None,
            "cutoff_minutes": cutoff, "reason": ""}
    if cutoff <= 0:
        return dict(base, reason="no_deadline")
    moment = starts_at(appointment_date, start_time)
    if moment is None or now is None:
        return dict(base, reason="no_slot")
    reference = now.replace(tzinfo=None) if now.tzinfo is not None else now
    minutes = int((moment - reference).total_seconds() // 60)
    return {"deadline_applies": True, "late": minutes < cutoff,
            "minutes_to_start": minutes, "cutoff_minutes": cutoff,
            "reason": ""}


def late_message(*, cutoff_minutes: int, minutes_to_start) -> str:
    """BR §19.4/§19.8 — the refusal a late cancellation answers with."""
    if minutes_to_start is None:
        when = "the appointment has no scheduled time"
    elif minutes_to_start < 0:
        when = f"the appointment was scheduled {abs(minutes_to_start)} minute(s) ago"
    else:
        when = f"the appointment starts in {minutes_to_start} minute(s)"
    return (f"{LATE_PREFIX}_requires_capability: this facility's cancellation "
            f"deadline is {cutoff_minutes} minute(s) before the appointment and "
            f"{when} — a late cancellation needs "
            f"{LATE_CANCELLATION_CAPABILITY} as well as a reason; ask an "
            "administrator, or keep the appointment")
