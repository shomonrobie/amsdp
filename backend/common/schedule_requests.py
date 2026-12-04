"""The rules of a doctor's schedule-change request — DR-WORK-04.

Why this module exists
----------------------
BR §15 makes "blocked dates and periods" part of schedule configuration and BR
§13.7 says a configuration change applies *prospectively*.  The service could
already write a blocked period (MP-16, ``scheduling/blocks.py``), but only an
administrator holding ``schedule.manage`` could do it: a doctor had **no way to
ask** for leave, and no record existed of who asked, who decided, why, or what
the decision did to the appointments already booked.  That is the capability
this work package adds.

The single fact every request records
-------------------------------------
A request records **a period in which the doctor is unavailable**, and the
request type is the reason class the doctor files it under:
``planned_leave``, ``sick_leave``, ``adjusted_hours`` or ``schedule_change``.
Approval applies exactly one ``schedule_blocks`` row — the same row the booking
guard and the availability read already consult — so this package adds a
*workflow*, never a second definition of availability.

Adjusting hours **upward**, or moving a session to another chamber, is schedule
*configuration*, which has its own audited administrative path
(``PATCH /api/v1/schedules/{id}`` and the session routes).  This workflow does
not duplicate it: a doctor who wants to start later files a windowed
unavailability for the hours they will not work, and the reviewer reads the
stated arrangement in the reason.  That narrowing is deliberate and is recorded
in the implementation report as a scope decision, not hidden.

Pure functions only — no database, no FastAPI, no policy, no audit.  The HTTP
and persistence half is ``scheduling/requests.py``; this half is the part that
can be tested without a PostgreSQL server (the ``test_schedule_request_contract``
module does exactly that).
"""

import re
from datetime import date, datetime

from common.schedule_blocks import normalise_window, window_label
from common.slots import is_hhmm

#: The one accepted date shape.  See :func:`parse_date`.
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

#: The four classes a doctor may file.  A closed vocabulary, like every other
#: enumerated value in the tree: an unknown type is refused rather than stored.
REQUEST_TYPES = ("planned_leave", "sick_leave", "adjusted_hours",
                 "schedule_change")

#: Types that are *leave* — a whole-day default is the ordinary case.
LEAVE_TYPES = ("planned_leave", "sick_leave")

#: Types that describe a narrower unavailability inside a working day.
HOURS_TYPES = ("adjusted_hours", "schedule_change")

#: The lifecycle.  ``pending`` is the only state that can be decided, and the
#: three terminal states are never deleted (``.clinerules`` §3).
PENDING = "pending"
APPROVED = "approved"
REJECTED = "rejected"
WITHDRAWN = "withdrawn"
STATUSES = (PENDING, APPROVED, REJECTED, WITHDRAWN)

#: Actions a request can carry, and the states each one is legal from.
ACTIONS = {
    "approve": (PENDING,),
    "reject": (PENDING,),
    "withdraw": (PENDING,),
}

#: Same bound and reason floor as a blocked period (``scheduling/blocks.py``):
#: a request is an operational unavailability, not a sabbatical, and a request
#: without a stated reason cannot be reviewed later.
MAX_REQUEST_DAYS = 366
MIN_REASON_LENGTH = 3
MAX_REASON_LENGTH = 200

#: Appointment statuses that still occupy a slot (BR §23.7).  Declared here so
#: the impact preview cannot disagree with the availability read
#: (``scheduling.main.ACTIVE_BOOKING_STATUSES``) or the booking guard
#: (``appointment.main.APPOINTMENT_ACTIVE_STATUSES``); the contract test asserts
#: the three tuples are identical, so a future edit to one of them fails a test
#: instead of silently changing what "affected" means.
OCCUPYING_STATUSES = ("BOOKED", "AWAITING_CONFIRMATION", "CONFIRMED",
                      "CHECKED_IN", "IN_QUEUE")

#: The refusal codes.  Stable strings, not sentences: the service turns them
#: into HTTP answers and the screen turns them into a caption in the user's
#: language, so neither has to parse prose.
ERRORS = {
    "request_type_unknown": "unknown request type",
    "start_date_required": "a start date is required",
    "date_format": "dates must be YYYY-MM-DD",
    "end_before_start": "the end date must not be earlier than the start date",
    "too_long": f"a request may cover at most {MAX_REQUEST_DAYS} days",
    "half_window": "give both times, or neither for the whole day",
    "time_format": "times must be HH:MM in 24-hour zero-padded form",
    "window_order": "the end time must be later than the start time",
    "reason_required": "a request must say why",
    "reason_short": f"the reason must be at least {MIN_REASON_LENGTH} characters",
    "reason_long": f"the reason must be at most {MAX_REASON_LENGTH} characters",
    "not_pending": "only a pending request can be decided",
    "decision_reason_required": "a decision must state its reason",
    "impact_mismatch": "the affected appointments changed since they were shown",
    "duplicate_request": "the same request is already pending for this doctor",
    "conflict_request": "another pending request already covers these hours",
    "already_decided": "this request already has a decision",
    "requester_only": "only the person who filed a request may withdraw it",
}


# ---------------------------------------------------------------------------
# Parsing and labels
# ---------------------------------------------------------------------------

def parse_date(value):
    """``YYYY-MM-DD`` → :class:`datetime.date`, or ``None`` when unreadable.

    The shape is checked before :func:`datetime.strptime`, which happily accepts
    ``2026-2-1``: the browser's own date input emits zero-padded ISO, so
    accepting a looser form here would make the server and the screen disagree
    about what a valid date is (``frontend/lib/scheduling/blocks.js`` uses the
    same strict pattern).
    """
    text = str(value or "").strip()
    if not ISO_DATE.match(text):
        return None
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None


def type_label(request_type) -> str:
    """The human/audit label of a request type — ``planned leave``."""
    return str(request_type or "").replace("_", " ").strip() or "request"


def window_kind(start_time, end_time) -> str:
    """Classify the stored/typed window exactly as a block does."""
    return normalise_window(start_time, end_time)[0]


def label_window(start_time, end_time) -> str:
    """``all day`` or ``09:00–11:00`` — the block module's own wording."""
    return window_label(start_time, end_time)


def block_reason(request_type, reason) -> str:
    """The ``reason`` a block created by approval carries.

    The block list is what a reception desk reads when an hour has gone, so the
    row says *which kind* of absence produced it as well as the doctor's own
    words.  Trimmed to the block column's own 200-character limit.
    """
    label = type_label(request_type)
    text = str(reason or "").strip()
    joined = f"{label}: {text}" if text else label
    return joined[:MAX_REASON_LENGTH]


# ---------------------------------------------------------------------------
# Validation — one decision point for the service and its tests
# ---------------------------------------------------------------------------

def validate_request(*, request_type, start_date, end_date=None, start_time=None,
                     end_time=None, reason=None):
    """Validate a filed request against the rules; never raises.

    Returns ``{"ok": True, "value": {...}}`` with the *normalised* values the
    service stores, or ``{"ok": False, "error": code}`` where *code* is a key of
    :data:`ERRORS`.  The normalisation matters: an omitted end date is the start
    date, an omitted window is ``(None, None)`` (whole day), and the reason is
    trimmed — the same three rules a blocked period already follows.
    """
    kind = str(request_type or "").strip()
    if kind not in REQUEST_TYPES:
        return {"ok": False, "error": "request_type_unknown"}

    first_text = str(start_date or "").strip()
    if not first_text:
        return {"ok": False, "error": "start_date_required"}
    first = parse_date(first_text)
    if first is None:
        return {"ok": False, "error": "date_format"}
    last_text = str(end_date or "").strip()
    last = parse_date(last_text) if last_text else first
    if last is None:
        return {"ok": False, "error": "date_format"}
    if last < first:
        return {"ok": False, "error": "end_before_start"}
    if (last - first).days + 1 > MAX_REQUEST_DAYS:
        return {"ok": False, "error": "too_long"}

    open_text = str(start_time or "").strip()
    close_text = str(end_time or "").strip()
    if bool(open_text) != bool(close_text):
        return {"ok": False, "error": "half_window"}
    if open_text:
        if not is_hhmm(open_text) or not is_hhmm(close_text):
            return {"ok": False, "error": "time_format"}
        if window_kind(open_text, close_text) != "window":
            return {"ok": False, "error": "window_order"}

    text = str(reason or "").strip()
    if not text:
        return {"ok": False, "error": "reason_required"}
    if len(text) < MIN_REASON_LENGTH:
        return {"ok": False, "error": "reason_short"}
    if len(text) > MAX_REASON_LENGTH:
        return {"ok": False, "error": "reason_long"}

    return {"ok": True, "value": {
        "request_type": kind,
        "start_date": first,
        "end_date": last,
        "start_time": open_text or None,
        "end_time": close_text or None,
        "reason": text,
    }}


def validate_decision(*, action, status, reason="", require_reason=None):
    """Validate a decision against the request's current status.

    ``approve``/``reject``/``withdraw`` are legal only from ``pending``; a
    rejection always states why, because "rejected" with no reason is not an
    auditable decision (BR §40) — ``require_reason`` defaults to exactly that, so
    a caller cannot forget it.  Returns the same shape as
    :func:`validate_request`.
    """
    decision = str(action or "").strip()
    wanted = ACTIONS.get(decision)
    if wanted is None:
        return {"ok": False, "error": "not_pending"}
    if str(status or "").strip() not in wanted:
        return {"ok": False, "error": "not_pending"}
    if require_reason is None:
        require_reason = decision == "reject"
    text = str(reason or "").strip()
    if require_reason and not text:
        return {"ok": False, "error": "decision_reason_required"}
    if text and len(text) < MIN_REASON_LENGTH:
        return {"ok": False, "error": "reason_short"}
    if len(text) > MAX_REASON_LENGTH:
        return {"ok": False, "error": "reason_long"}
    return {"ok": True, "value": {"reason": text}}


# ---------------------------------------------------------------------------
# Overlap and duplication — "prevent conflicting or duplicate requests"
# ---------------------------------------------------------------------------

def _span(row):
    """``(start, end, start_minutes, end_minutes)`` for a request-shaped dict."""
    first = row.get("start_date")
    last = row.get("end_date") or first
    if isinstance(first, date):
        first, last = first.isoformat(), last.isoformat()
    kind, start, end = normalise_window(row.get("start_time"),
                                        row.get("end_time"))
    return (str(first or ""), str(last or ""),
            None if kind != "window" else start,
            None if kind != "window" else end)


def windows_overlap(candidate, other) -> bool:
    """Do two request windows share a moment?

    A whole-day span overlaps every other span on its dates; two windows overlap
    only when their hours intersect, and touching windows (one ending exactly
    when the next begins) do not — the same rule the booking guard applies to a
    blocked period, so the workflow cannot invent a stricter conflict than the
    enforcement has.
    """
    a_start, a_end, a_from, a_to = _span(candidate)
    b_start, b_end, b_from, b_to = _span(other)
    if not (a_start and a_end and b_start and b_end):
        return False
    if a_start > b_end or b_start > a_end:
        return False
    if a_from is None or b_from is None:
        return True
    return a_from < b_to and b_from < a_to


def is_duplicate(candidate, other) -> bool:
    """The same request filed twice: same type, same dates, same window."""
    if str(candidate.get("request_type")) != str(other.get("request_type")):
        return False
    a_start, a_end, a_from, a_to = _span(candidate)
    b_start, b_end, b_from, b_to = _span(other)
    return (a_start, a_end, a_from, a_to) == (b_start, b_end, b_from, b_to)


# ---------------------------------------------------------------------------
# Impact — what approval would do to the appointments already booked
# ---------------------------------------------------------------------------

def impact_summary(appointments) -> dict:
    """Count and classify the appointments a request's window would cover.

    *appointments* are dicts carrying at least ``id``, ``date`` and ``status``;
    the service builds them from the ``appointments`` rows inside the window.
    The summary carries **no patient identity**: the reviewer is shown the count,
    the days, the statuses and the ids, and the stored snapshot keeps the same
    minimum (BR §41, data minimisation).  A snapshot that copied patient names
    into an audit payload would widen the trail for no operational reason.
    """
    rows = [row for row in (appointments or ()) if isinstance(row, dict)]
    by_status = {}
    for row in rows:
        status = str(row.get("status") or "UNKNOWN")
        by_status[status] = by_status.get(status, 0) + 1
    days = sorted({str(row.get("date")) for row in rows if row.get("date")})
    return {
        "count": len(rows),
        "by_status": dict(sorted(by_status.items())),
        "days": len(days),
        "first_date": days[0] if days else "",
        "last_date": days[-1] if days else "",
        "appointment_ids": [str(row.get("id")) for row in rows
                            if row.get("id")][:50],
        "truncated": len(rows) > 50,
    }


def enforceable(start_date, end_date, today=None) -> dict:
    """Would a block created by approving this request change anything?

    BR §13.7: a configuration change applies prospectively.  A request covering
    only dates that have already passed is a **record**, not an enforcement: it
    is still stored and still audited (a doctor may file sick leave after the
    fact), but the reviewer is told plainly that nothing will be blocked from
    being booked, so nobody believes a past day was protected.
    """
    first = start_date if isinstance(start_date, date) else parse_date(start_date)
    last = end_date if isinstance(end_date, date) else parse_date(end_date)
    moment = today or date.today()
    if first is None or last is None:
        return {"enforceable": False, "from": "", "past_only": False}
    if last < moment:
        return {"enforceable": False, "from": "", "past_only": True}
    return {"enforceable": True, "from": max(first, moment).isoformat(),
            "past_only": False}
