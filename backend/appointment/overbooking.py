"""Controlled appointment overbooking — BR §22 (MP-13).

What the approved rule already says
-----------------------------------
BR §22 is an **approved product rule**, not an invitation to design one:

1. overbooking is configurable and **disabled by default**;
2. the Facility Admin configures permitted limits **within Super Admin limits**;
3. limits may be scoped by doctor, schedule, date, branch/location or model;
4. **only authorized users** may exceed normal capacity;
5. **every** overbooking action requires a reason and an audit record;
6. normal capacity must be **distinguishable** from additional capacity;
7. overbooking cannot bypass tenant isolation or create an invalid
   slot/serial assignment;
8. when disabled or the limit is reached, the booking is **rejected with a
   clear explanation**.

BR §23.7–8 and §51 add the concurrency clause: capacity is validated atomically
at save time, so concurrent bookings cannot exceed it "except through authorized
overbooking". That is why the allowance in this module is expressed as a
**ceiling the database constraint can still enforce** (see
:func:`overbook_decision`): the seat numbers simply run past the published
capacity, and ``slot_allocations`` stays unique. The guard is never weakened —
it is told a larger, explicit, recorded number.

What this module is
-------------------
Pure decision arithmetic and scope resolution over a configuration dict. It
imports no FastAPI, no SQLAlchemy and no database, so the whole allowance policy
is unit-testable — and every refusal is decided *before* a row is written.

Nothing here chooses a policy the Business Rules do not: the numeric platform
ceiling (:data:`MAX_OVERBOOKING_ALLOWANCE`) mirrors the sibling unscheduled
override's ceiling in :mod:`common.config`, and the scope dimensions are the ones
§22.3 names. Where a rule genuinely is not specified, the module fails closed and
the decision is recorded as an open item in the W5.2 report rather than guessed.
"""

from common.config import (
    DEFAULT_OVERBOOKING_ALLOWANCE as DEFAULT_ALLOWANCE,
    DEFAULT_OVERBOOKING_ENABLED as DEFAULT_ENABLED,
    MAX_OVERBOOKING_ALLOWANCE as MAX_ALLOWANCE,
)

#: The capability that permits exceeding normal capacity (BR §22.4).
#:
#: It is a *new* capability name but **not a new privilege invented for
#: convenience**: §22.4 requires that exceeding capacity be authorised, and no
#: existing capability means "may exceed this slot's capacity". It is narrower
#: than the authority that books: ``receptionist``, ``doctor`` and ``assistant``
#: do not hold a wildcard ``appointment.*``, so they do not hold it, while the
#: administrative roles do — which is the split §22.2 assumes (the administrator
#: configures the limit and is the person who may reach it).
OVERBOOKING_CAPABILITY = "appointment.overbook"

#: The platform ceiling a Facility Admin configures *within* (BR §22.2).  Small
#: on purpose: an overbooking allowance is an exception that keeps a clinic
#: running, not a second capacity.  Five is the same order of magnitude as the
#: sibling ``unscheduled_daily_limit`` and is the number every refusal message
#: quotes, so an operator can see the ceiling without reading code.
#:
#: Defined in :mod:`common.config` — the one place a configuration bound is
#: allowed to live — and re-exported here so callers of the allowance logic do
#: not have to reach into two modules for one policy.
MAX_OVERBOOKING_ALLOWANCE = MAX_ALLOWANCE

#: One extra patient per slot is what a clinic actually asks for ("he travelled
#: from far away, squeeze him in").  Anything larger is typed in deliberately.
DEFAULT_OVERBOOKING_ALLOWANCE = DEFAULT_ALLOWANCE

#: BR §22.1 — disabled by default, so an organization that has never configured
#: anything keeps exactly the capacity behaviour it had before this release.
DEFAULT_OVERBOOKING_ENABLED = DEFAULT_ENABLED

#: Why an allowance request was not honoured.  Empty means it was.
NOT_DISABLED = ""
DISABLED = "disabled"
NOT_IN_DOCTOR_SCOPE = "doctor"
NOT_IN_BRANCH_SCOPE = "branch"
NOT_IN_DATE_SCOPE = "date"

#: The audit action recorded for every booking that used additional capacity
#: (BR §22.5).  One event, one appointment, before/after numbers in the row.
AUDIT_ACTION = "appointment.overbooked"


def effective_capacity(capacity: int, reserved: int = 0) -> int:
    """The bookable capacity of a slot: published capacity minus the walk-in
    reserve, never below one.

    The same arithmetic ``_guard_slot`` has always used, lifted here so the
    overbooking limit and the capacity check cannot drift apart.
    """
    return max(int(capacity or 1) - max(int(reserved or 0), 0), 1)


def _iso_day(value) -> str:
    """``YYYY-MM-DD`` for a date, datetime or ISO string; ``None`` if unreadable."""
    if value is None:
        return None
    try:
        return value.strftime("%Y-%m-%d")
    except AttributeError:
        pass
    text = str(value).strip()
    return text[:10] if len(text) >= 10 else None


def resolve_allowance(cfg: dict, *, doctor_id: str, branch_id: str,
                      appointment_date) -> tuple[int, str]:
    """How many patients *this* booking may add beyond capacity, and why not.

    Returns ``(allowance, reason)``.  ``allowance`` is ``0`` — never a widened
    value — when overbooking is disabled, when the request falls outside the
    configured scope, or when the configuration is malformed.  ``reason`` is one
    of :data:`DISABLED`, :data:`NOT_IN_DOCTOR_SCOPE`,
    :data:`NOT_IN_BRANCH_SCOPE`, :data:`NOT_IN_DATE_SCOPE`, or empty.

    Scope (BR §22.3) is applied dimension by dimension, and every dimension is
    permissive **only when it is configured**: an empty doctor list and an absent
    branch/date window mean "not restricted here", not "unlimited" — the
    allowance is always the bounded number from the configuration.
    """
    cfg = cfg or {}
    if not cfg.get("enabled"):
        return 0, DISABLED
    if cfg.get("invalid"):
        # A configured date bound could not be read.  Fail closed rather than
        # treat the policy as open-ended (BR §22.2: the limit is the one the
        # administrator configured, never one the code inferred).
        return 0, DISABLED
    try:
        allowance = int(cfg.get("allowance") or 0)
    except (TypeError, ValueError):
        return 0, DISABLED
    if allowance <= 0:
        return 0, DISABLED
    doctors = cfg.get("doctor_ids") or ()
    if doctors and doctor_id not in doctors:
        return 0, NOT_IN_DOCTOR_SCOPE
    branch = cfg.get("branch_id")
    if branch and branch != (branch_id or ""):
        return 0, NOT_IN_BRANCH_SCOPE
    day = _iso_day(appointment_date)
    date_from, date_to = cfg.get("date_from"), cfg.get("date_to")
    if date_from and (day is None or day < date_from):
        return 0, NOT_IN_DATE_SCOPE
    if date_to and (day is None or day > date_to):
        return 0, NOT_IN_DATE_SCOPE
    return min(allowance, MAX_OVERBOOKING_ALLOWANCE), NOT_DISABLED


def overbook_decision(*, normal_capacity: int, booked: int,
                      allowance: int) -> dict:
    """The one arithmetic the capacity guard and the seat claim both obey.

    ``limit`` is the ceiling a booking may reach — *normal capacity plus the
    authorised allowance*.  The caller hands exactly this number to
    :func:`common.capacity.claim_seat`, so the database's unique
    ``(doctor, date, slot, seat)`` constraint keeps enforcing a hard ceiling even
    when two requests race: they can both succeed only while seats remain below
    ``limit``.  Overbooking therefore **raises** the number the guard is told; it
    never bypasses the guard (BR §22.7, §23.7).

    ``is_overbook`` is true when this booking itself occupies additional
    capacity, which is the distinction BR §22.6 requires in the record.
    """
    normal = max(int(normal_capacity or 0), 1)
    used = max(int(booked or 0), 0)
    extra = max(int(allowance or 0), 0)
    limit = normal + extra
    if used >= limit:
        return {"allowed": False, "normal_capacity": normal, "limit": limit,
                "booked": used, "extra_used": 0, "extra_remaining": 0,
                "seat": None, "is_overbook": False}
    seat = used + 1
    return {"allowed": True, "normal_capacity": normal, "limit": limit,
            "booked": used, "seat": seat,
            "extra_used": max(seat - normal, 0),
            "extra_remaining": max(limit - seat, 0),
            "is_overbook": seat > normal}


def scope_label(cfg: dict) -> str:
    """A short, audit-friendly description of the configured scope (BR §22.3)."""
    cfg = cfg or {}
    doctors = cfg.get("doctor_ids") or []
    window = ""
    if cfg.get("date_from") and cfg.get("date_to"):
        window = f"{cfg['date_from']}..{cfg['date_to']}"
    elif cfg.get("date_from"):
        window = f"from {cfg['date_from']}"
    elif cfg.get("date_to"):
        window = f"to {cfg['date_to']}"
    return "; ".join([
        "doctors: " + (", ".join(doctors) if doctors else "all"),
        "branch: " + (cfg.get("branch_id") or "all"),
        "dates: " + (window or "all")])


def disabled_message(capacity: int) -> str:
    """BR §22.8 — refuse with a clear explanation, naming the number."""
    return (f"overbooking_disabled: this slot is full (capacity {capacity}) and "
            "this organization has not enabled overbooking — choose another "
            "slot, or ask an administrator to enable a bounded allowance")


def out_of_scope_message(reason: str, capacity: int) -> str:
    """BR §22.8 — the allowance exists but does not cover *this* booking."""
    where = {NOT_IN_DOCTOR_SCOPE: "this doctor",
             NOT_IN_BRANCH_SCOPE: "this branch",
             NOT_IN_DATE_SCOPE: "this date"}.get(reason, "this booking")
    return (f"overbooking_not_in_scope: the slot is full (capacity {capacity}) "
            f"and overbooking is not permitted for {where} — choose another "
            "slot, or ask an administrator to widen the policy")


def limit_message(*, normal_capacity: int, allowance: int, booked: int) -> str:
    """BR §22.8 — the bounded allowance is used, so the answer is no."""
    return (f"overbook_limit: the slot is full (capacity {normal_capacity}) and "
            f"the overbooking allowance of {allowance} patient(s) is also used "
            f"({booked} booked) — reject this booking or ask an administrator "
            "to raise the limit")


def refusal_message(*, reason: str, capacity: int) -> str:
    """The refusal for an overbooking request the policy will not honour."""
    if reason == DISABLED:
        return disabled_message(capacity)
    return out_of_scope_message(reason, capacity)
