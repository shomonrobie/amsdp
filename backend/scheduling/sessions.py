"""Clinic sessions with a chamber — AMSDP-FACILITY-DOCTOR-01.

``schedules`` says *when* a doctor is available; ``schedule_sessions`` says *when
and where*.  This module owns the session rows and keeps
``Schedule.slot_templates`` as their derived projection, so the appointment
calendar (which reads templates) keeps working unchanged while the chamber,
floor and department become real, queryable columns.

Conflict safety has two layers:

* the **database** refuses the deterministic case — one active session per
  ``(room, weekday, start)`` and per ``(doctor, weekday, start)``, through the
  partial unique indexes created in migration ``f7d2b4c6e8a1``;
* the **service** refuses partial overlaps — 09:00–13:00 against 10:00–12:00 in
  the same chamber — inside a transaction that locks the chamber row with
  ``SELECT ... FOR UPDATE``.  An EXCLUDE constraint would need ``btree_gist``,
  which this deployment does not have.

A conflict answers **409**: the request is well-formed, the schedule state
refuses it, and the client can retry with another chamber or time.  A chamber or
department from another branch is a **422**, because the body names something
that cannot belong to the parent resource, and a foreign tenant never reaches
this code at all — the organization always comes from the token.
"""

import re
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError

from common.audit import record_audit
from common.auth import (
    AuthContext, require_any_permission, require_branch_access,
    require_permission,
)
from common.branch_scope import branch_is_operating
from common.database import SessionFactory
from common.models import (
    Doctor, DoctorBranch, FacilityDepartment, FacilityFloor, FacilityRoom,
    Schedule, ScheduleBlock, ScheduleSession,
)
from common.schedule_blocks import first_covering, window_label
from common.slots import normalise_template
from common.timeutil import operational_today

router = APIRouter()

SERVICE = "scheduling"

#: ``HH:MM`` in 24-hour form.  Times are stored as zero-padded strings so that
#: lexicographic comparison is chronological comparison, in SQL and in Python.
HHMM = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")

#: Weekday convention shared with ``Schedule.slot_templates``: 0 = Monday.
DAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
             "Saturday", "Sunday")

SESSION_STATUSES = ("active", "inactive")


# ---------------------------------------------------------------------------
# Doctor scope (DR-SCOPE-02)
# ---------------------------------------------------------------------------

#: Why this exists.  DR-SCOPE-01 confined a doctor's *appointment*, *patient*,
#: *queue* and *dashboard* reads to their own record, but the schedules service was
#: left on branch scope alone — so a doctor holding ``schedule.read`` could list
#: every doctor's sessions in their branch and open any schedule by id.  BR §7.4
#: names "their own schedule" explicitly.  The three-state rule is the same one
#: ``AuthContext.doctor_scope`` documents and ``appointment.appt_filters`` applies;
#: it is restated here because the two services do not share a module and a
#: cross-service import would couple two deployables.
#
#: This is a **read** scope only.  Writing a schedule or a session still requires
#: ``schedule.manage`` / ``schedule.*``, which a doctor does not hold.

def apply_doctor_scope(query, auth: AuthContext, doctor_id: Optional[str] = None,
                       column=None):
    """Narrow a schedule/session query to the doctors *auth* may read.

    Three states, exactly as :meth:`common.auth.AuthContext.doctor_scope`:

    * ``None`` — no doctor confinement (every non-clinical role): ``doctor_id`` is
      a plain filter;
    * ``[]`` — a doctor/assistant with **no** active assignment: a **403**, because
      they may read no schedule at all (fail closed, never "the whole branch");
    * a non-empty list — the query is filtered to it, and a request-supplied id
      outside it is a non-disclosing **404**, indistinguishable from an unknown id
      (``.clinerules`` §3).
    """
    column = ScheduleSession.doctor_id if column is None else column
    scope = auth.doctor_scope()
    if scope is None:
        return query.filter(column == doctor_id) if doctor_id else query
    if not scope:
        raise HTTPException(403, "doctor scope required")
    if doctor_id and doctor_id not in scope:
        raise HTTPException(404, "not found")
    return query.filter(column.in_(scope))


def require_doctor_scope(auth: AuthContext, doctor_id: Optional[str]) -> None:
    """404 unless *doctor_id* is inside the caller's doctor scope.

    The single-record form of :func:`apply_doctor_scope`, for the routes that load
    one schedule, session or block by id: the answer is the same 404 an unknown id
    gets, so a probe cannot tell "exists but not yours" from "does not exist".
    """
    if not auth.may_read_doctor(doctor_id):
        raise HTTPException(404, "not found")


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class SessionCreate(BaseModel):
    """A new recurring session inside an existing schedule."""

    day_of_week: int
    start_time: str
    end_time: str
    room_id: Optional[str] = None
    floor_id: Optional[str] = None
    department_id: Optional[str] = None
    slot_duration_minutes: int = 15
    max_patients: int = 1
    effective_from: Optional[str] = None
    effective_to: Optional[str] = None


class SessionUpdate(BaseModel):
    """Partial update.  ``room_id=None`` means *unchanged*, not *clear*."""

    day_of_week: Optional[int] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    room_id: Optional[str] = None
    floor_id: Optional[str] = None
    department_id: Optional[str] = None
    clear_chamber: bool = False
    slot_duration_minutes: Optional[int] = None
    max_patients: Optional[int] = None
    effective_from: Optional[str] = None
    effective_to: Optional[str] = None
    status: Optional[str] = None


class SessionPreviewRequest(BaseModel):
    """A batch of *proposed* sessions to judge without writing anything.

    One request per doctor, because the doctor is the thing every verdict is
    about: the branch is in the path, the doctor in the body, and each session
    entry has exactly the shape ``SessionCreate`` accepts — so the preview and the
    publish cannot disagree about what a session is.
    """

    doctor_id: str
    sessions: list[SessionCreate] = []


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def _hhmm(value, field: str) -> str:
    text = (value or "").strip()
    if not HHMM.match(text):
        raise HTTPException(422, f"{field} must be HH:MM in 24-hour form")
    return text


def _minutes(value: str) -> int:
    hours, minutes = value.split(":")
    return int(hours) * 60 + int(minutes)


def _day(value) -> int:
    try:
        day = int(value)
    except (TypeError, ValueError):
        raise HTTPException(422, "day_of_week must be a number 0..6")
    if day < 0 or day > 6:
        raise HTTPException(422, "day_of_week must be a number 0..6")
    return day


def _bounded(value, field: str, low: int, high: int) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise HTTPException(422, f"{field} must be a number")
    if number < low or number > high:
        raise HTTPException(422, f"{field} must be between {low} and {high}")
    return number


def _date(value, field: str):
    text = (value or "").strip()
    if not text:
        return None
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(422, f"{field} must be YYYY-MM-DD")


def _window(start: str, end: str):
    """Refuse an inverted or empty time window before it reaches the database."""
    if _minutes(end) <= _minutes(start):
        raise HTTPException(422, "end_time must be later than start_time")
    return start, end


def _effective_from(value, field: str, session, org_id: str):
    """Parse a request-supplied ``effective_from`` and refuse a past date (D-6).

    Owner decision D-6 (approved 2026-12-04) makes the facility's **operating
    day** the floor for a date the *client supplies*: a session that starts before
    today publishes hours that can never be booked, so the operator would be shown
    a success that changes nothing.

    The convention is the one the rest of the product already uses (BR §8):
    :func:`common.timeutil.operational_today` — the organization's own time zone,
    never the container's UTC date.  An org with no readable zone falls back to
    ``AMSDP_FACILITY_TZ`` and then ``Asia/Dhaka``, so the rule never becomes
    "always refuse" on a host with a different clock.

    **Only a request-supplied value is judged.**  A date already stored is history
    and is left exactly as it is: an edit that does not name ``effective_from``
    cannot rewrite it, and this function is never applied to a value read back
    from the database.
    """
    day = _date(value, field)
    if day is None:
        return None
    today = operational_today(session, org_id)
    if day < today:
        raise HTTPException(
            422, f"{field} must not be earlier than the facility operating day "
                 f"({today.isoformat()})")
    return day


# ---------------------------------------------------------------------------
# Preview vocabulary (P2)
# ---------------------------------------------------------------------------

#: The most proposed sessions one preview will judge.  A bound, not a policy: the
#: preview is read-only, but an unbounded batch is an unbounded number of overlap
#: reads against a table the operator is about to write to.
PREVIEW_MAX_SESSIONS = 200

#: Verdict codes a preview may return.  A **closed** vocabulary — the client
#: renders a label per code and publishes only where the server set
#: ``publishable``, so a code this module has never heard of can never be read as
#: a green light.
#:
#: ``ok`` / ``covered_by_leave`` / ``outside_effective_range`` publish (201);
#: ``duplicate`` / ``doctor_overlap`` / ``chamber_overlap`` are the 409 family;
#: the rest are 422.  The two warning codes are publishable on purpose: a session
#: under approved leave is legitimate (the leave may be temporary) and a window
#: outside its own effective range is the operator's own date choice — but both
#: must be *seen*, so they carry ``warning = True``.
PREVIEW_PUBLISHABLE = ("ok", "covered_by_leave", "outside_effective_range")

#: Chamber refusals, mapped from the exact message :func:`resolve_chamber` raises
#: to the preview's own code.  Exact matching, with a fallback, because the create
#: path deliberately answers one 422 family: a message that is re-worded lands on
#: ``chamber_invalid`` (still a refusal, still 422) rather than on a false ``ok``.
PREVIEW_CHAMBER_REFUSALS = {
    "chamber not found in this branch": ("chamber_not_in_branch", 422),
    "chamber is retired; choose an active chamber": ("chamber_retired", 422),
    "chamber belongs to a different floor": ("chamber_conflicting_parent", 422),
    "chamber belongs to a different department": ("chamber_conflicting_parent", 422),
    "floor not found in this branch": ("floor_not_in_branch", 422),
    "floor is retired; choose an active floor": ("floor_retired", 422),
    "department not found in this branch": ("department_not_in_branch", 422),
    "department is retired; choose an active one": ("department_retired", 422),
    "department belongs to a different floor": ("department_conflicting_parent", 422),
}


# ---------------------------------------------------------------------------
# Lookup helpers
# ---------------------------------------------------------------------------

def session_dict(row: ScheduleSession) -> dict:
    """The canonical session payload (chamber names included, ids always)."""
    return {
        "id": row.id,
        "organization_id": row.organization_id,
        "branch_id": row.branch_id,
        "schedule_id": row.schedule_id,
        "doctor_id": row.doctor_id,
        "doctor_name": row.doctor.name if row.doctor else "",
        "day_of_week": row.day_of_week,
        "day_name": DAY_NAMES[row.day_of_week] if 0 <= (row.day_of_week or 0) <= 6 else "",
        "start_time": row.start_time,
        "end_time": row.end_time,
        "floor_id": row.floor_id,
        "floor_name": row.floor.name if row.floor else "",
        "department_id": row.department_id,
        "department_name": row.department.name if row.department else "",
        "room_id": row.room_id,
        "room_name": row.room.name if row.room else "",
        "slot_duration_minutes": row.slot_duration_minutes or 15,
        "max_patients": row.max_patients or 1,
        "effective_from": str(row.effective_from) if row.effective_from else "",
        "effective_to": str(row.effective_to) if row.effective_to else "",
        "status": row.status or "active",
        "created_at": str(row.created_at) if row.created_at else "",
        "updated_at": str(row.updated_at) if row.updated_at else "",
    }


def scoped_schedule(session, auth: AuthContext, schedule_id: str) -> Schedule:
    """The schedule row inside the caller's organization, or a 404.

    DR-SCOPE-02: the doctor scope is applied here, once, so every route that loads
    a schedule by id (sessions, blocks, availability) answers a foreign doctor's
    schedule exactly as it answers an unknown one.
    """
    schedule = session.query(Schedule).filter(
        Schedule.id == schedule_id,
        Schedule.organization_id == auth.organization_id).first()
    if schedule is None:
        raise HTTPException(404, "not found")
    require_doctor_scope(auth, schedule.doctor_id)
    return schedule


def scoped_session(session, auth: AuthContext, session_id: str) -> ScheduleSession:
    row = session.query(ScheduleSession).filter(
        ScheduleSession.id == session_id,
        ScheduleSession.organization_id == auth.organization_id).first()
    if row is None:
        raise HTTPException(404, "not found")
    require_doctor_scope(auth, row.doctor_id)
    return row


def _require_branch_assignment(session, doctor_id: str, branch_id: str) -> None:
    """A doctor can only hold sessions at a branch they are assigned to."""
    row = session.query(DoctorBranch).filter(
        DoctorBranch.doctor_id == doctor_id,
        DoctorBranch.branch_id == branch_id,
        DoctorBranch.status == "active").first()
    if row is None:
        raise HTTPException(
            422, "doctor is not assigned to this branch; assign the branch first")


def resolve_chamber(session, org_id: str, branch_id: str, floor_id=None,
                    department_id=None, room_id=None):
    """Validate the chamber triplet and derive what the client left out.

    Returns ``(floor_id, department_id, room_id)``.  When a room is given, its
    floor and department are authoritative: a request that also names a
    different floor is contradictory, not merely redundant, and is refused.
    """
    if room_id:
        room = session.query(FacilityRoom).filter(
            FacilityRoom.id == room_id,
            FacilityRoom.organization_id == org_id).first()
        if room is None or room.branch_id != branch_id:
            raise HTTPException(422, "chamber not found in this branch")
        if (room.status or "active") != "active":
            raise HTTPException(422, "chamber is retired; choose an active chamber")
        if floor_id and floor_id != room.floor_id:
            raise HTTPException(422, "chamber belongs to a different floor")
        if department_id and department_id != room.department_id:
            raise HTTPException(422, "chamber belongs to a different department")
        return (room.floor_id, room.department_id, room.id)
    if floor_id:
        floor = session.query(FacilityFloor).filter(
            FacilityFloor.id == floor_id,
            FacilityFloor.organization_id == org_id).first()
        if floor is None or floor.branch_id != branch_id:
            raise HTTPException(422, "floor not found in this branch")
        if (floor.status or "active") != "active":
            raise HTTPException(422, "floor is retired; choose an active floor")
    if department_id:
        department = session.query(FacilityDepartment).filter(
            FacilityDepartment.id == department_id,
            FacilityDepartment.organization_id == org_id).first()
        if department is None or department.branch_id != branch_id:
            raise HTTPException(422, "department not found in this branch")
        if (department.status or "active") != "active":
            raise HTTPException(422, "department is retired; choose an active one")
        if floor_id and department.floor_id and department.floor_id != floor_id:
            raise HTTPException(422, "department belongs to a different floor")
    return (floor_id, department_id, None)


def _date_ranges_overlap(a_from, a_to, b_from, b_to) -> bool:
    """Whether two effective date ranges can be in force on a common day.

    ``None`` on a side means unbounded on that side (the caller inherited no
    range), so it can only widen the intersection.  VS-07: without this a
    date-limited or one-off session collided with a weekly session that had
    already ended — or had not yet begun.
    """
    if a_to is not None and b_from is not None and a_to < b_from:
        return False
    if b_to is not None and a_from is not None and b_to < a_from:
        return False
    return True


def overlapping_session(session, *, org_id: str, doctor_id: str,
                        room_id=None, day_of_week: int, start_time: str,
                        end_time: str, exclude_id=None,
                        effective_from=None, effective_to=None):
    """The first active session that collides with the proposed window.

    Two windows overlap when ``start < other_end and end > other_start`` — the
    zero-padded ``HH:MM`` strings compare chronologically.  Touching windows
    (09:00–12:00 and 12:00–15:00) do not overlap.

    When the caller supplies the proposed session's own effective range, a row
    whose effective range cannot meet it is not a collision (VS-07).
    """
    query = session.query(ScheduleSession).filter(
        ScheduleSession.organization_id == org_id,
        ScheduleSession.day_of_week == day_of_week,
        ScheduleSession.status == "active",
        ScheduleSession.start_time < end_time,
        ScheduleSession.end_time > start_time)
    if exclude_id:
        query = query.filter(ScheduleSession.id != exclude_id)
    for row in query.all():
        if not _date_ranges_overlap(row.effective_from, row.effective_to,
                                    effective_from, effective_to):
            continue
        if row.doctor_id == doctor_id:
            return ("doctor", row)
        if room_id and row.room_id == room_id:
            return ("chamber", row)
    return (None, None)


def _conflict_message(kind: str, row, day_of_week: int) -> str:
    """The 409 sentence for a collision — one wording for create and preview.

    The preview's ``reason`` has to be the answer publish *will* give, or the
    operator is told two different things about one window.  Both callers
    therefore build the sentence here; the strings are unchanged from the
    messages ``assert_no_conflict`` has always returned.
    """
    if kind == "doctor":
        return (f"this doctor already holds {row.start_time}-{row.end_time} "
                f"on {DAY_NAMES[day_of_week]}")
    return (f"this chamber is already booked {row.start_time}-{row.end_time} "
            f"on {DAY_NAMES[day_of_week]}")


def assert_no_conflict(session, *, org_id: str, doctor_id: str,
                       branch_id: str, room_id=None, day_of_week: int,
                       start_time: str, end_time: str, exclude_id=None,
                       effective_from=None, effective_to=None) -> None:
    """Refuse a double-booking, serialising concurrent attempts on a row lock.

    The lock is taken *before* the overlap read so that a second transaction
    waits for the first to commit and then sees its row — the check cannot be
    raced.  ``btree_gist`` is unavailable here, so the exclusion is cooperative
    rather than declarative; the partial unique indexes still catch the
    exact-start collision even for a caller that bypasses this function.
    """
    if room_id:
        session.query(FacilityRoom).filter(
            FacilityRoom.id == room_id).with_for_update().first()
    else:
        session.query(DoctorBranch).filter(
            DoctorBranch.doctor_id == doctor_id,
            DoctorBranch.branch_id == branch_id).with_for_update().first()
    kind, row = overlapping_session(
        session, org_id=org_id, doctor_id=doctor_id, room_id=room_id,
        day_of_week=day_of_week, start_time=start_time, end_time=end_time,
        exclude_id=exclude_id, effective_from=effective_from,
        effective_to=effective_to)
    if kind in ("doctor", "chamber"):
        raise HTTPException(409, _conflict_message(kind, row, day_of_week))


def sync_slot_templates(session, schedule: Schedule) -> None:
    """Rebuild ``schedule.slot_templates`` from its active sessions.

    The appointment calendar and ``available-slots`` read this projection, so a
    session must never be persisted without it.  ``session_id``/``room_id`` are
    carried along for the UI; the calendar ignores keys it does not know.

    MP-18 / D-1: the rebuild is a **merge**, not a replacement.  A schedule may
    declare its published hours before it declares any session — ``POST
    /api/v1/schedules`` does exactly that — so a blind rebuild from the session
    rows deleted the doctor's declared clinic hours the first time a session was
    added.  Entries the schedule itself declares carry no ``session_id`` and are
    kept; entries derived from a session always carry one and are always
    rebuilt, which is what lets a retired session's window disappear.
    """
    rows = session.query(ScheduleSession).filter(
        ScheduleSession.schedule_id == schedule.id,
        ScheduleSession.status == "active").all()
    rows.sort(key=lambda r: (r.day_of_week, r.start_time))
    from_sessions = [{
        "day_of_week": row.day_of_week,
        "start_time": row.start_time,
        "end_time": row.end_time,
        "slot_duration_minutes": row.slot_duration_minutes or 15,
        "max_patients": row.max_patients or 1,
        "session_id": row.id,
        "room_id": row.room_id,
        # VS-07: the projection must stay date-scoped.  Without these the
        # availability read and the booking guard republished a date-limited
        # (or one-off) session on every matching weekday.  ``getattr`` keeps the
        # light-weight session doubles the audit tests use working unchanged.
        "effective_from": (str(getattr(row, "effective_from", None))
                           if getattr(row, "effective_from", None) else ""),
        "effective_to": (str(getattr(row, "effective_to", None))
                         if getattr(row, "effective_to", None) else ""),
    } for row in rows]
    covered = {(t["day_of_week"], t["start_time"], t["end_time"])
               for t in from_sessions}
    declared = []
    for template in (schedule.slot_templates or []):
        normal = normalise_template(template)
        if normal is None or "session_id" in template:
            continue
        key = (normal["day_of_week"], normal["start_time"], normal["end_time"])
        if key in covered:
            continue
        covered.add(key)
        declared.append(template)
    schedule.slot_templates = declared + from_sessions


def windows_map(templates) -> dict:
    """``{"0 09:00-10:00": 1}`` — the payload ``schedule.templates_changed`` uses.

    Kept local rather than imported from ``main``: ``main`` imports this module's
    router, so an import back would be circular.  Both sides derive the window
    through :func:`common.slots.normalise_template`, so they cannot disagree about
    what a window is or which capacity belongs to it.
    """
    out = {}
    for template in templates or []:
        normal = normalise_template(template)
        if normal is None:
            continue
        key = (f"{normal['day_of_week']} "
               f"{normal['start_time']}-{normal['end_time']}")
        out[key] = normal["max_patients"]
    return out


def audit_template_projection(session, schedule: Schedule, auth: AuthContext,
                              reason: str) -> None:
    """Rebuild the schedule projection **and audit the schedule row it changes**.

    MP-18: a session write is also a schedule write.  ``slot_templates`` is the
    projection the calendar and ``available-slots`` read, and
    :func:`sync_slot_templates` overwrites it on every session create, edit and
    retire — so without this event the schedule row changed with no
    ``schedule.*`` audit record, which is exactly the silent mutation MP-18's
    acceptance criterion forbids.

    The event is the same ``schedule.templates_changed`` the schedule ``PATCH``
    writes, with the same ``{"windows": …}`` shape, so one search finds a hours
    change wherever it was made.  It is emitted **only when the published
    windows or their capacity actually moved**: re-chambering a session, or
    editing one whose window is unchanged, records no schedule event because the
    schedule's hours did not change — the room it moved to is the *session's*
    field and is carried by ``schedule.session.update``.
    """
    stored_before = list(schedule.slot_templates or [])
    sync_slot_templates(session, schedule)
    stored_after = list(schedule.slot_templates or [])
    before, after = windows_map(stored_before), windows_map(stored_after)
    if before == after:
        return
    record_audit(session, service=SERVICE, org_id=schedule.organization_id,
                 action="schedule.templates_changed", target_type="schedule",
                 target_id=schedule.id, actor_id=auth.user_id,
                 actor_role=auth.role, branch_id=schedule.branch_id,
                 before={"windows": before}, after={"windows": after},
                 reason=reason)


# ---------------------------------------------------------------------------
# Preview (P2) — the read-only pre-flight
# ---------------------------------------------------------------------------

def _preview_verdict(session, *, auth: AuthContext, doctor: Doctor, schedule,
                     branch_id: str, data: SessionCreate, index: int, today,
                     assigned: bool, blocks, simulated: list) -> dict:
    """One proposed session's verdict.  **Reads only — never writes.**

    The checks run in the *same order* ``create_session`` runs them, so the
    answer here is the answer publish will give rather than a second opinion:
    payload shape → past date (D-6) → branch assignment → chamber → conflict.

    Two deliberate differences from the write path:

    * no row lock.  ``assert_no_conflict`` takes ``SELECT … FOR UPDATE`` to
      serialise concurrent writers; a read-only pre-flight must not, or an
      operator pressing *Preview* would block a colleague's commit.  The
      consequence is honest and is stated in the answer: a preview is a snapshot
      and publish re-runs every guard, so a window that became occupied between
      the two is refused at publish time with 409.  The preview is advisory;
      publish is authoritative.
    * a proposed session is also compared with the ones this batch already found
      acceptable (``simulated``), because a batch that publishes two overlapping
      windows would fail on its own second row.
    """
    payload = {
        "index": index,
        "day_of_week": data.day_of_week,
        "start_time": (data.start_time or "").strip(),
        "end_time": (data.end_time or "").strip(),
        "room_id": data.room_id or "",
        "effective_from": "",
        "effective_to": "",
        "verdict": "invalid",
        "status_code": 422,
        "reason": "",
        "publishable": False,
        "warning": False,
    }

    def judge(code: str, status_code: int, reason: str = "") -> dict:
        payload.update(verdict=code, status_code=status_code, reason=reason,
                       publishable=code in PREVIEW_PUBLISHABLE,
                       warning=code in PREVIEW_PUBLISHABLE and code != "ok")
        return dict(payload)

    try:
        day = _day(data.day_of_week)
        start, end = _window(_hhmm(data.start_time, "start_time"),
                             _hhmm(data.end_time, "end_time"))
        _bounded(data.slot_duration_minutes, "slot_duration_minutes", 5, 480)
        _bounded(data.max_patients, "max_patients", 1, 500)
    except HTTPException as exc:
        return judge("invalid", 422, str(exc.detail))
    payload["day_of_week"] = day
    payload["start_time"], payload["end_time"] = start, end

    try:
        effective_from = (_effective_from(data.effective_from, "effective_from",
                                          session, auth.organization_id)
                          or (schedule.effective_from if schedule else None))
        effective_to = (_date(data.effective_to, "effective_to")
                        or (schedule.effective_to if schedule else None))
        if effective_from and effective_to and effective_to < effective_from:
            return judge("invalid", 422,
                         "effective_to must not be earlier than effective_from")
    except HTTPException as exc:
        # D-6 is the only date rule about *time* rather than shape, so it keeps
        # its own code: the operator must see "in the past", not "malformed".
        code = "past_date" if "operating day" in str(exc.detail) else "invalid"
        return judge(code, 422, str(exc.detail))
    payload["effective_from"] = str(effective_from) if effective_from else ""
    payload["effective_to"] = str(effective_to) if effective_to else ""

    if not assigned:
        return judge("branch_not_assigned", 422,
                     "doctor is not assigned to this branch; assign the branch "
                     "first")
    try:
        _, _, room_id = resolve_chamber(
            session, auth.organization_id, branch_id,
            data.floor_id, data.department_id, data.room_id)
    except HTTPException as exc:
        code, status_code = PREVIEW_CHAMBER_REFUSALS.get(
            str(exc.detail), ("chamber_invalid", 422))
        return judge(code, status_code, str(exc.detail))
    payload["room_id"] = room_id or ""
    kind, conflict = overlapping_session(
        session, org_id=auth.organization_id, doctor_id=doctor.id,
        room_id=room_id, day_of_week=day, start_time=start, end_time=end,
        effective_from=effective_from, effective_to=effective_to)
    if kind:
        identical = (conflict.doctor_id == doctor.id
                     and conflict.day_of_week == day
                     and conflict.start_time == start
                     and conflict.end_time == end)
        if identical:
            return judge("duplicate", 409,
                         f"this session already exists — {start}–{end} on "
                         f"{DAY_NAMES[day]}")
        return judge("doctor_overlap" if kind == "doctor" else "chamber_overlap",
                     409, _conflict_message(kind, conflict, day))

    for other in simulated:
        if other["day_of_week"] != day:
            continue
        if not _date_ranges_overlap(other.get("effective_from"),
                                    other.get("effective_to"),
                                    effective_from, effective_to):
            continue
        if not (start < other["end_time"] and end > other["start_time"]):
            continue
        if other["doctor_id"] == doctor.id:
            return judge(
                "doctor_overlap", 409,
                f"another session in this preview already holds "
                f"{other['start_time']}–{other['end_time']} on {DAY_NAMES[day]}")
        if room_id and other["room_id"] == room_id:
            return judge(
                "chamber_overlap", 409,
                f"another session in this preview already books this chamber "
                f"{other['start_time']}–{other['end_time']} on {DAY_NAMES[day]}")

    # Publishable from here on.  A session is *availability* and a block is
    # unavailability that wins at booking time (MP-16), so neither warning below
    # is a refusal — but both must be *seen* before publish, which is why they are
    # verdicts rather than silence.
    first_day = today + timedelta(days=(day - today.weekday()) % 7)
    if effective_from and effective_from > first_day:
        first_day = effective_from
    if effective_to and first_day > effective_to:
        verdict = judge(
            "outside_effective_range", 201,
            f"the window never opens: the next {DAY_NAMES[day]} is "
            f"{first_day.isoformat()}, after effective_to "
            f"{effective_to.isoformat()}")
    else:
        block = first_covering(blocks, first_day, start, end)
        if block is not None:
            verdict = judge(
                "covered_by_leave", 201,
                f"the doctor is blocked {block.start_date.isoformat()}–"
                f"{block.end_date.isoformat()} "
                f"({window_label(getattr(block, 'start_time', None), getattr(block, 'end_time', None))}) "
                f"on {first_day.isoformat()}")
        else:
            verdict = judge("ok", 201)

    simulated.append({"doctor_id": doctor.id, "room_id": room_id,
                      "day_of_week": day, "start_time": start, "end_time": end,
                      "effective_from": effective_from,
                      "effective_to": effective_to})
    return verdict


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/api/v1/schedules/{schedule_id}/sessions")
def list_schedule_sessions(
    schedule_id: str,
    include_retired: bool = Query(False),
    # WPA-1 F-2.3: a session read is a schedule read.  `schedule.read` is held by
    # every role that reads a timetable — the administrative roles through
    # `schedule.*`, the doctor directly, and the front desk because booking
    # resolves a doctor's sessions before it offers a slot (the grant is in
    # `common/permissions.py`).  Branch and doctor scope below are unchanged.
    auth: AuthContext = Depends(require_permission("schedule.read")),
):
    """The schedule's sessions, ordered by weekday then start time."""
    session = SessionFactory()
    try:
        schedule = scoped_schedule(session, auth, schedule_id)
        require_branch_access(schedule.branch_id, service=SERVICE)(auth)
        query = session.query(ScheduleSession).filter(
            ScheduleSession.schedule_id == schedule.id)
        if not include_retired:
            query = query.filter(ScheduleSession.status == "active")
        rows = query.all()
        rows.sort(key=lambda r: (r.day_of_week, r.start_time))
        return [session_dict(row) for row in rows]
    finally:
        session.close()


@router.post("/api/v1/schedules/{schedule_id}/sessions", status_code=201)
def create_session(
    schedule_id: str, data: SessionCreate,
    # AMSDP-SCHED-MULTI-DIM-01 / owner decision D-1: the administrative roles
    # keep entering through ``schedule.manage``; the front desk enters through the
    # narrow ``schedule.session.create``.  Nothing below this line changed — the
    # branch assignment, chamber, conflict, tenant and doctor-scope checks, the
    # row lock and the per-session audit event all still apply to both.
    auth: AuthContext = Depends(
        require_any_permission("schedule.manage", "schedule.session.create")),
):
    """Add a clinic session — weekday, window and chamber — to a schedule.

    The doctor and the branch come from the schedule, never from the body: a
    session cannot be used to move a doctor into a branch they are not assigned
    to, and it cannot be used to reach another tenant's schedule.
    """
    session = SessionFactory()
    try:
        schedule = scoped_schedule(session, auth, schedule_id)
        require_branch_access(schedule.branch_id, service=SERVICE)(auth)
        # D-PICK-1 (Product Owner approval, 2026-12-06): a retired branch must not
        # gain a new clinic session — that is new operating work.  The guard
        # middleware already refuses a *session* whose own branch was retired; this
        # answers the other shape, where an organization-wide caller's session sits
        # in an active branch while the schedule's branch has since been retired.
        if not branch_is_operating(session, schedule.branch_id):
            raise HTTPException(422, "branch is not active")
        _require_branch_assignment(session, schedule.doctor_id, schedule.branch_id)
        day = _day(data.day_of_week)
        start, end = _window(_hhmm(data.start_time, "start_time"),
                             _hhmm(data.end_time, "end_time"))
        floor_id, department_id, room_id = resolve_chamber(
            session, auth.organization_id, schedule.branch_id,
            data.floor_id, data.department_id, data.room_id)
        # VS-07: the effective range is computed before the conflict check so a
        # date-limited (one-off) session is compared with rows it can actually
        # meet in time, not with every same-weekday session that ever existed.
        effective_from = (_effective_from(data.effective_from, "effective_from",
                                          session, auth.organization_id)
                          or schedule.effective_from)
        effective_to = (_date(data.effective_to, "effective_to")
                        or schedule.effective_to)
        if effective_from and effective_to and effective_to < effective_from:
            raise HTTPException(
                422, "effective_to must not be earlier than effective_from")
        assert_no_conflict(
            session, org_id=auth.organization_id,
            doctor_id=schedule.doctor_id, branch_id=schedule.branch_id,
            room_id=room_id, day_of_week=day, start_time=start, end_time=end,
            effective_from=effective_from, effective_to=effective_to)
        row = ScheduleSession(
            organization_id=auth.organization_id,
            branch_id=schedule.branch_id,
            schedule_id=schedule.id,
            doctor_id=schedule.doctor_id,
            day_of_week=day, start_time=start, end_time=end,
            floor_id=floor_id, department_id=department_id, room_id=room_id,
            slot_duration_minutes=_bounded(
                data.slot_duration_minutes, "slot_duration_minutes", 5, 480),
            max_patients=_bounded(data.max_patients, "max_patients", 1, 500),
            effective_from=effective_from,
            effective_to=effective_to,
            status="active",
        )
        session.add(row)
        session.flush()
        audit_template_projection(session, schedule, auth, "session created")
        record_audit(
            session, service=SERVICE, org_id=auth.organization_id,
            action="schedule.session.create", target_type="schedule_session",
            target_id=row.id, actor_id=auth.user_id, actor_role=auth.role,
            branch_id=row.branch_id, after=session_dict(row))
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            raise HTTPException(
                409, "another active session already starts at this time")
        return session_dict(row)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.post("/api/v1/branches/{branch_id}/sessions/preview")
def preview_sessions(
    branch_id: str, data: SessionPreviewRequest,
    # D-1: whoever may publish may preview.  The preview writes nothing, so this
    # is the same entrance, not a wider one.
    auth: AuthContext = Depends(
        require_any_permission("schedule.manage", "schedule.session.create")),
):
    """Judge proposed sessions **without writing anything** (P2).

    Why an endpoint rather than client-side guesswork: a duplicate, a doctor
    double-booking and a chamber clash are all facts only the server holds, and a
    receptionist holds no ``schedule.read`` — the front desk cannot list the
    sessions it must not collide with (D-1).  The pre-flight is therefore the one
    way an operator can see the verdicts *before* the partial-failure report.

    It is deliberately keyed on the **branch and doctor**, not on a
    ``schedule_id``: the front desk's first publish has no schedule container yet,
    and a preview that had to create one would no longer be read-only.

    Reads only: no ``session.add``, no row lock, no commit.  A denial inside the
    batch is a *verdict in a 200*, not a 4xx — the batch itself succeeded — while
    a foreign branch or foreign doctor is still the non-disclosing 404 the rest of
    the service gives, and is recorded by the denial middleware.
    """
    require_branch_access(branch_id, service=SERVICE)(auth)
    require_doctor_scope(auth, data.doctor_id)
    if len(data.sessions) > PREVIEW_MAX_SESSIONS:
        raise HTTPException(
            422, f"at most {PREVIEW_MAX_SESSIONS} sessions may be previewed at "
                 "once")
    session = SessionFactory()
    try:
        doctor = session.query(Doctor).filter(
            Doctor.id == data.doctor_id,
            Doctor.organization_id == auth.organization_id).first()
        if doctor is None:
            raise HTTPException(404, "not found")
        if (doctor.status or "active").lower() != "active":
            raise HTTPException(
                422, "doctor is not active and cannot be scheduled")
        # The schedule the publish loop will resolve: the doctor's active schedule
        # at this branch.  Read, never created — an empty container is a write.
        schedule = session.query(Schedule).filter(
            Schedule.doctor_id == doctor.id,
            Schedule.organization_id == auth.organization_id,
            Schedule.branch_id == branch_id,
            Schedule.status == "active").first()
        today = operational_today(session, auth.organization_id)
        assigned = session.query(DoctorBranch).filter(
            DoctorBranch.doctor_id == doctor.id,
            DoctorBranch.branch_id == branch_id,
            DoctorBranch.status == "active").first() is not None
        # per **doctor**, not per schedule (MP-16): a block is the doctor's
        # unavailability wherever they hold a clinic.
        blocks = session.query(ScheduleBlock).filter(
            ScheduleBlock.organization_id == auth.organization_id,
            ScheduleBlock.doctor_id == doctor.id,
            ScheduleBlock.status == "active").all()
        simulated = []
        verdicts = [
            _preview_verdict(
                session, auth=auth, doctor=doctor, schedule=schedule,
                branch_id=branch_id, data=item, index=index, today=today,
                assigned=assigned, blocks=blocks, simulated=simulated)
            for index, item in enumerate(data.sessions)]
        return {
            "branch_id": branch_id,
            "doctor_id": doctor.id,
            "doctor_name": doctor.name or "",
            "schedule_id": schedule.id if schedule is not None else "",
            "facility_today": today.isoformat(),
            "verdicts": verdicts,
            "publishable": sum(1 for v in verdicts if v["publishable"]),
            "refused": sum(1 for v in verdicts if not v["publishable"]),
        }
    finally:
        session.close()


@router.patch("/api/v1/sessions/{session_id}")
def update_session(
    session_id: str, data: SessionUpdate,
    auth: AuthContext = Depends(require_permission("schedule.manage")),
):
    """Move a session, re-chamber it, or retire it.

    Editing re-runs the same conflict check as creation, excluding the row
    itself — otherwise a session could be moved onto a colleague's window.
    """
    session = SessionFactory()
    try:
        row = scoped_session(session, auth, session_id)
        require_branch_access(row.branch_id, service=SERVICE)(auth)
        before = session_dict(row)
        if data.day_of_week is not None:
            row.day_of_week = _day(data.day_of_week)
        if data.start_time is not None:
            row.start_time = _hhmm(data.start_time, "start_time")
        if data.end_time is not None:
            row.end_time = _hhmm(data.end_time, "end_time")
        _window(row.start_time, row.end_time)
        if data.slot_duration_minutes is not None:
            row.slot_duration_minutes = _bounded(
                data.slot_duration_minutes, "slot_duration_minutes", 5, 480)
        if data.max_patients is not None:
            row.max_patients = _bounded(data.max_patients, "max_patients", 1, 500)
        if data.clear_chamber:
            row.floor_id = None
            row.department_id = None
            row.room_id = None
        elif data.room_id is not None:
            row.floor_id, row.department_id, row.room_id = resolve_chamber(
                session, row.organization_id, row.branch_id,
                data.floor_id, data.department_id, data.room_id)
        elif data.floor_id is not None or data.department_id is not None:
            row.floor_id, row.department_id, row.room_id = resolve_chamber(
                session, row.organization_id, row.branch_id,
                data.floor_id if data.floor_id is not None else row.floor_id,
                (data.department_id if data.department_id is not None
                 else row.department_id),
                row.room_id)
        if data.effective_from is not None:
            # D-6: a *request-supplied* date is judged against the facility's
            # operating day.  A stored date is history: this branch is reached
            # only when the body names a value, so an unrelated edit (a chamber
            # move, a capacity change) cannot rewrite the past.
            row.effective_from = _effective_from(
                data.effective_from, "effective_from", session,
                row.organization_id)
        if data.effective_to is not None:
            row.effective_to = _date(data.effective_to, "effective_to")
        if data.status is not None:
            status = data.status.strip()
            if status not in SESSION_STATUSES:
                raise HTTPException(
                    422, "status must be one of " + ", ".join(SESSION_STATUSES))
            row.status = status
        if (row.status or "active") == "active":
            if (row.effective_from and row.effective_to
                    and row.effective_to < row.effective_from):
                raise HTTPException(
                    422, "effective_to must not be earlier than effective_from")
            _require_branch_assignment(session, row.doctor_id, row.branch_id)
            assert_no_conflict(
                session, org_id=row.organization_id, doctor_id=row.doctor_id,
                branch_id=row.branch_id, room_id=row.room_id,
                day_of_week=row.day_of_week, start_time=row.start_time,
                end_time=row.end_time, exclude_id=row.id,
                effective_from=row.effective_from,
                effective_to=row.effective_to)
        session.flush()
        audit_template_projection(session, row.schedule, auth, "session updated")
        after = session_dict(row)
        record_audit(
            session, service=SERVICE, org_id=row.organization_id,
            action="schedule.session.update", target_type="schedule_session",
            target_id=row.id, actor_id=auth.user_id, actor_role=auth.role,
            branch_id=row.branch_id, before=before, after=after)
        # Q5: a session's capacity is the number the booking path enforces, so a
        # change to it is its own auditable event rather than a field buried in
        # the generic update payload.
        if before["max_patients"] != after["max_patients"]:
            record_audit(
                session, service=SERVICE, org_id=row.organization_id,
                action="schedule.session.capacity_change",
                target_type="schedule_session", target_id=row.id,
                actor_id=auth.user_id, actor_role=auth.role,
                branch_id=row.branch_id,
                before={"max_patients": before["max_patients"]},
                after={"max_patients": after["max_patients"]},
                reason="session capacity")

        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            raise HTTPException(
                409, "another active session already starts at this time")
        return session_dict(row)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.delete("/api/v1/sessions/{session_id}")
def retire_session(
    session_id: str,
    auth: AuthContext = Depends(require_permission("schedule.manage")),
):
    """Retire a session by setting ``status="inactive"``.

    Never a hard delete: appointments already booked into this window carry a
    snapshot of the chamber, and the audit trail must keep naming the row.
    Retiring is idempotent — a second call answers the same payload.
    """
    session = SessionFactory()
    try:
        row = scoped_session(session, auth, session_id)
        require_branch_access(row.branch_id, service=SERVICE)(auth)
        if (row.status or "active") == "inactive":
            return session_dict(row)
        before = session_dict(row)
        row.status = "inactive"
        session.flush()
        audit_template_projection(session, row.schedule, auth, "session retired")
        record_audit(
            session, service=SERVICE, org_id=row.organization_id,
            action="schedule.session.retire", target_type="schedule_session",
            target_id=row.id, actor_id=auth.user_id, actor_role=auth.role,
            branch_id=row.branch_id, before=before,
            after={"status": "inactive"})
        session.commit()
        return session_dict(row)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.get("/api/v1/branches/{branch_id}/sessions")
def list_branch_sessions(
    branch_id: str,
    doctor_id: str = Query(None),
    include_retired: bool = Query(False),
    auth: AuthContext = Depends(require_permission("schedule.read")),
):
    """Every active session in a branch — the chamber-occupancy view.

    DR-SCOPE-02: the branch is *where* the caller may read; the doctor scope is
    *whose* sessions.  Both apply.  A doctor sees their own sessions in the branch,
    never a colleague's, and naming a colleague's ``doctor_id`` is a 404 — the
    live finding was Dr Anwar's schedules page listing Dr Sabrina's and Dr
    Fatima's sessions.  The doctor-directory visibility setting does **not** widen
    this: it governs directory listing, not schedule access, and nothing here reads
    it.
    """
    require_branch_access(branch_id, service=SERVICE)(auth)
    session = SessionFactory()
    try:
        query = session.query(ScheduleSession).filter(
            ScheduleSession.organization_id == auth.organization_id,
            ScheduleSession.branch_id == branch_id)
        query = apply_doctor_scope(query, auth, doctor_id,
                                   ScheduleSession.doctor_id)
        if not include_retired:
            query = query.filter(ScheduleSession.status == "active")
        rows = query.all()
        rows.sort(key=lambda r: (r.day_of_week, r.start_time, r.doctor_id))
        return [session_dict(row) for row in rows]
    finally:
        session.close()


@router.get("/api/v1/doctors/{doctor_id}/sessions")
def list_doctor_sessions(
    doctor_id: str,
    branch_id: str = Query(None),
    include_retired: bool = Query(False),
    auth: AuthContext = Depends(require_permission("schedule.read")),
):
    """A doctor's sessions, with their chambers — the doctor screen's read.

    DR-SCOPE-02: a doctor reads their own; a colleague's id is the same
    non-disclosing 404 an unknown id gets (checked before the lookup, so the two
    answers cannot be told apart).
    """
    require_doctor_scope(auth, doctor_id)
    session = SessionFactory()
    try:
        doctor = session.query(Doctor).filter(
            Doctor.id == doctor_id,
            Doctor.organization_id == auth.organization_id).first()
        if doctor is None:
            raise HTTPException(404, "not found")
        if branch_id:
            require_branch_access(branch_id, service=SERVICE)(auth)
        query = session.query(ScheduleSession).filter(
            ScheduleSession.doctor_id == doctor.id,
            ScheduleSession.organization_id == auth.organization_id)
        if branch_id:
            query = query.filter(ScheduleSession.branch_id == branch_id)
        if not include_retired:
            query = query.filter(ScheduleSession.status == "active")
        rows = query.all()
        rows.sort(key=lambda r: (r.day_of_week, r.start_time))
        return [session_dict(row) for row in rows]
    finally:
        session.close()




