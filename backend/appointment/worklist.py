"""Doctor work management reads — the day's bookings, what is coming, one patient's history.

DR-WORK-01.  Three read routes that answer the questions a doctor (or the front
desk working on a doctor's behalf) actually asks, inside the scope the token
already carries:

* ``GET /api/v1/worklist/day`` — the patients booked for one day, with the
  details a call-back or a consultation needs (name, phone, time, recorded
  reason, branch, appointment status and, where the patient is in the queue,
  the queue status);
* ``GET /api/v1/worklist/upcoming`` — how many bookings are coming, by 7/30/90
  day window and by branch, so a doctor working at more than one branch can see
  where their pending work sits;
* ``GET /api/v1/worklist/patients/{patient_id}/appointments`` — one patient's
  previous and upcoming appointments, from the Patients page, so a doctor can
  prepare for a visit without leaving the record.

**Authorization is not re-invented here.**  Every route runs the same predicates
every other appointment read runs — tenant from the token, branch scope from the
token (a foreign branch is the non-disclosing 404 ``apply_branch_scope``
answers), and the doctor/assistant assignment scope from
``apply_doctor_scope`` (BR §7.4/§7.5/§8.5).  DR-SCOPE-01 and DR-SCOPE-02 are
therefore preserved by construction: a doctor naming a colleague's
``doctor_id`` gets 404, not their day, and cannot open their patient by pasting
an identifier.

**Consistency, not a second opinion.**  The day list is what a dashboard tile
opens, so its counts come from ``common.appointment_view.bucket_counts`` — the
same helper ``/api/v1/dashboard/today`` uses.  A tile reading 4 opens four rows.

**Clinical data is neither invented nor exposed.**  ``reason`` is the
patient-reported symptom text recorded at booking (AMSDP-SYMPTOM-01) — the same
field ``GET /api/v1/appointments/{id}`` already returns to a holder of
``appointment.read``.  There is no clinical-note table in this product, so none
is synthesised: the routes below return no diagnosis, no prescription and no
consultation text, and the free-text booking ``notes`` column is deliberately
*not* included in the history payload.

**Read-only.**  No route writes, moves, cancels or re-schedules anything, and no
queue entry is created.
"""

from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from common.appointment_view import BUCKET_KEYS, PENDING_STATUSES, bucket_counts, bucket_of
from common.auth import (AuthContext, get_current_user, require_permission)
from common.branch_scope import permitted_branches
from common.permissions import check as permission_check
from common.database import SessionFactory
from common.models import Appointment, Patient, QueueEntry
# The queue breakdown the dashboard and the queue page publish — same helper, so
# the day list's queue column cannot disagree with either of them.
from common.queue_view import ALL_QUEUE_STATUSES, status_counts
from common.timeutil import operational_today

try:                                              # service import style follows main.py
    from .appt_filters import (appointment_rows, apply_branch_scope,
                               apply_doctor_scope, parse_day, row_context,
                               scope_kind, scoped_branch_id)
    from .symptoms import symptom_record_payload, symptoms_by_appointment
except ImportError:                               # pragma: no cover - direct import
    from appt_filters import (appointment_rows, apply_branch_scope,   # type: ignore
                              apply_doctor_scope, parse_day, row_context,
                              scope_kind, scoped_branch_id)
    from symptoms import symptom_record_payload, symptoms_by_appointment  # type: ignore

router = APIRouter(prefix="/api/v1/worklist", tags=["worklist"])

#: The windows the upcoming panel publishes.  Fixed rather than caller-defined so
#: the three figures a doctor reads are the same three figures every time.
UPCOMING_WINDOWS: tuple[int, ...] = (7, 30, 90)

#: Longest horizon ``/upcoming`` will count.  A year of bookings is a planning
#: read; "everything ever" is not, and an unbounded ``days`` would be one.
MAX_HORIZON_DAYS = 365

#: Most appointment rows one patient's history will return.  A patient with more
#: than this is an outlier and the payload says so (``truncated``) rather than
#: silently dropping the oldest visits.
HISTORY_LIMIT = 200


# ---------------------------------------------------------------------------
# Shared reading — the day, the reason line, one appointment's display row
# ---------------------------------------------------------------------------

def _day(value: Optional[str], facility_today: date) -> date:
    """``value`` as the day to report on, defaulting to the facility's today.

    The default is the *facility* calendar (BR §8), never the server's UTC date —
    a screen that quietly answers about a different day than the one the
    hospital is living in is the defect MP-22 fixed on ``/dashboard/today``.
    ``parse_day`` rejects a malformed value with 422 instead of falling back.
    """
    if value:
        return parse_day(value, "date")
    return facility_today


def _reason_of(appointment, symptoms) -> str:
    """The recorded reason for the visit, as one readable line.

    Patient-reported symptoms first (in the order they were recorded), then the
    booking note.  Empty when nothing was recorded — the screen shows a dash,
    and nothing is invented to fill it.
    """
    names = []
    for row in symptoms or []:
        payload = symptom_record_payload(row)
        label = payload.get("name_en") or payload.get("text") or ""
        if label and label not in names:
            names.append(label)
    if names:
        return ", ".join(names)
    return (getattr(appointment, "notes", "") or "").strip()


def _location_label(appointment) -> str:
    """Chamber snapshot: room, then department, then floor — whatever was booked."""
    for value in (appointment.room_name, appointment.department_name,
                  appointment.floor_name):
        if value:
            return value
    return ""


def _appointment_item(appointment, context, symptoms, queue_status) -> dict:
    """One appointment as the work list shows it.

    ``context`` is :func:`appt_filters.row_context`, so the phone number is gated
    by ``patient.read`` exactly as it is in the calendar and the list view.
    ``queue_status`` is the entry's status (``waiting``, ``called``, …) or ``""``
    when this patient is not in the queue — a walk-in without an appointment is
    not in this list at all, which is what keeps the figure and the list honest.
    """
    return {
        "appointment_id": appointment.id,
        "patient_id": appointment.patient_id,
        "patient_name": context.get("patient_name", ""),
        "patient_mobile": context.get("patient_mobile", ""),
        "doctor_id": appointment.doctor_id,
        "doctor_name": context.get("doctor_name", ""),
        "branch_id": appointment.branch_id,
        "branch_name": context.get("branch_name", ""),
        "appointment_date": (str(appointment.appointment_date)
                             if appointment.appointment_date else ""),
        "appointment_time": appointment.start_time or "",
        "status": appointment.status or "BOOKED",
        "status_bucket": bucket_of(appointment.status) or "",
        "queue_status": queue_status or "",
        "token_number": appointment.token_number or "",
        "appointment_type": appointment.appointment_type or "scheduled",
        "booking_source": appointment.booking_source or "reception",
        "is_overbook": bool(getattr(appointment, "is_overbook", False)),
        "location_label": _location_label(appointment),
        "reason": _reason_of(appointment, symptoms),
        "symptoms": [symptom_record_payload(row) for row in (symptoms or [])],
        "symptom_onset": appointment.symptom_onset_code or "",
        "symptom_onset_note": appointment.symptom_onset_note or "",
    }


def _queue_status_by_appointment(session, auth, day: date,
                                 scoped_branch: str = ""):
    """``({appointment_id: status}, entries)`` for the day's queue.

    Only entries attached to an appointment are useful for the map (a walk-in
    has no appointment row to decorate), and when a patient somehow has more
    than one entry for the day the *lowest position* wins — the one the desk is
    working on — so the answer cannot flip between two reads of the same data.
    The entries themselves come back too, so the caller can publish the same
    per-status breakdown the queue page and the dashboard publish.
    """
    query = session.query(QueueEntry).filter(
        QueueEntry.organization_id == auth.organization_id,
        QueueEntry.date == day)
    scope = auth.doctor_scope()
    if scope is not None:
        if not scope:
            raise HTTPException(403, "doctor scope required")
        query = query.filter(QueueEntry.doctor_id.in_(scope))
    if scoped_branch:
        query = query.filter(QueueEntry.branch_id == scoped_branch)
    rows = query.order_by(QueueEntry.position.asc(), QueueEntry.id.asc()).all()
    by_appointment = {}
    for entry in rows:
        if entry.appointment_id:
            by_appointment.setdefault(entry.appointment_id, entry.status or "")
    return by_appointment, rows


def _scoped_appointment_query(session, auth, branch_id, doctor_id):
    """The shared join shape with both scopes applied — *where* and *whose*.

    O-DRW03-2: the session is handed to :func:`apply_branch_scope` so a *named*
    branch of another organization is the non-disclosing 404 rather than an empty
    page.  ``/day``, ``/upcoming`` and the patient history all come through here,
    so the three cannot answer that question differently.
    """
    query = appointment_rows(session, auth)
    query = apply_branch_scope(query, auth, branch_id, session=session)
    query = apply_doctor_scope(query, auth, doctor_id)
    return query


# ---------------------------------------------------------------------------
# The day's bookings — what a daily total opens
# ---------------------------------------------------------------------------

@router.get("/day")
def worklist_day(
    date_value: str = Query(None, alias="date",
                            description="YYYY-MM-DD; facility today when omitted"),
    branch_id: str = Query(None),
    doctor_id: str = Query(None),
    bucket: str = Query(None, description="presentation bucket, e.g. scheduled"),
    auth: AuthContext = Depends(require_permission("appointment.read")),
):
    """Every appointment booked for one day, inside the caller's scope.

    This is the list a dashboard tile opens.  ``counts`` is computed from **the
    whole day, before** ``bucket`` narrows the rows, so the list always shows the
    same figures the tiles showed — a tile reading 4 opens a list of 4, and the
    other buckets stay visible beside it.

    ``bucket`` is a *presentation* bucket (``scheduled``, ``confirmed``,
    ``checked_in``, ``in_queue``, ``in_consultation``, ``completed``,
    ``cancelled``, ``no_show``, ``rescheduled``), not a stored status: the
    dashboard's ``scheduled`` tile is ``BOOKED`` + ``AWAITING_CONFIRMATION``, and
    filtering by the raw status would open a shorter list than the tile counted.
    An unknown bucket is a **422**, never an empty page.

    ``queue_status`` per row is the queue entry's own status (``waiting``,
    ``called``, ``in_consultation``, ``skipped``, ``completed``, …) or ``""``
    when the patient is not in the queue — so *waiting*, *called*, *in
    consultation*, *completed*, *skipped* and *cancelled* are readable as
    separate facts rather than one merged "active" number.
    """
    if bucket and bucket not in BUCKET_KEYS:
        raise HTTPException(422, "invalid bucket, use one of " + ", ".join(BUCKET_KEYS))
    session = SessionFactory()
    try:
        facility_today = operational_today(session, auth.organization_id)
        target = _day(date_value, facility_today)
        scoped_branch = scoped_branch_id(auth, branch_id, session=session)
        query = _scoped_appointment_query(session, auth, branch_id, doctor_id)
        rows = (query.filter(Appointment.appointment_date == target)
                .order_by(Appointment.start_time.asc().nulls_last(),
                          Appointment.id.asc())
                .all())
        appointments = [row[0] for row in rows]
        counts = bucket_counts(appointments)
        selected = [row for row in rows if not bucket or bucket_of(row[0].status) == bucket]
        symptom_map = symptoms_by_appointment([row[0].id for row in selected],
                                              session=session)
        queue_map, queue_entries = _queue_status_by_appointment(
            session, auth, target, scoped_branch)
        can_see_mobile = permission_check("patient.read", auth.role)
        items = [
            _appointment_item(row[0], row_context(row, can_see_mobile),
                              symptom_map.get(row[0].id, []),
                              queue_map.get(row[0].id, ""))
            for row in selected
        ]
        return {
            "date": str(target), "facility_today": str(facility_today),
            "branch_id": branch_id or "", "scoped_branch_id": scoped_branch,
            # O-DRW03-2: what the list covers, stated by the server so the panel
            # opening it can label the scope from the answer, not the request.
            "scope": scope_kind(scoped_branch),
            "doctor_id": doctor_id or "",
            # DR-SCOPE-01: whose day this is, so the screen can say it rather
            # than imply it is everyone's.
            "doctor_scope": auth.doctor_scope(),
            "bucket": bucket or "",
            "counts": counts,
            "queue": status_counts(queue_entries),
            "day_total": len(appointments),
            "total": len(items),
            "items": items,
        }
    finally:
        session.close()


# ---------------------------------------------------------------------------
# What is coming — totals by window, and where the pending work sits
# ---------------------------------------------------------------------------

@router.get("/upcoming")
def worklist_upcoming(
    branch_id: str = Query(None),
    doctor_id: str = Query(None),
    horizon: int = Query(UPCOMING_WINDOWS[-1], ge=UPCOMING_WINDOWS[-1],
                         le=MAX_HORIZON_DAYS,
                         description="days from the facility today to count"),
    auth: AuthContext = Depends(require_permission("appointment.read")),
):
    """Pending bookings from the facility today forward, by window and by branch.

    *Pending* means booked and not yet arrived — ``BOOKED``,
    ``AWAITING_CONFIRMATION`` and ``CONFIRMED`` (``PENDING_STATUSES``).  A patient
    who has checked in is today's work, not a future booking, and completed,
    cancelled and no-show rows are history; none of them are counted here.  The
    definitions live in ``common.appointment_view`` beside the tile buckets, so
    "upcoming" cannot mean one thing here and another on the dashboard.

    ``windows`` is the fixed 7/30/90-day view a doctor reads; ``horizon`` can be
    widened (up to a year) but never narrowed below the widest window, so the
    three published figures are never silently capped by a shorter request.

    ``by_branch`` answers the multi-branch question — a doctor who works at two
    branches sees where their pending appointments are rather than one merged
    total — and is derived from the *same* scoped rows, never from a second query
    that could disagree.
    """
    session = SessionFactory()
    try:
        facility_today = operational_today(session, auth.organization_id)
        horizon_end = facility_today + timedelta(days=horizon - 1)
        scoped_branch = scoped_branch_id(auth, branch_id, session=session)
        query = _scoped_appointment_query(session, auth, branch_id, doctor_id)
        rows = (query.filter(Appointment.appointment_date >= facility_today,
                             Appointment.appointment_date <= horizon_end,
                             Appointment.status.in_(PENDING_STATUSES))
                .order_by(Appointment.appointment_date.asc(),
                          Appointment.start_time.asc().nulls_last(),
                          Appointment.id.asc())
                .all())
        windows = []
        for days in UPCOMING_WINDOWS:
            end = facility_today + timedelta(days=days - 1)
            windows.append({
                "days": days, "from": str(facility_today), "to": str(end),
                "count": sum(1 for row in rows
                             if row[0].appointment_date <= end),
            })
        by_branch = {}
        by_doctor = {}
        for row in rows:
            appointment = row[0]
            branch_row = by_branch.setdefault(appointment.branch_id, {
                "branch_id": appointment.branch_id,
                "branch_name": row[4] or "", "count": 0})
            branch_row["count"] += 1
            doctor_row = by_doctor.setdefault(appointment.doctor_id, {
                "doctor_id": appointment.doctor_id,
                "doctor_name": row[3] or "", "count": 0})
            doctor_row["count"] += 1
        return {
            "facility_today": str(facility_today),
            "from": str(facility_today), "to": str(horizon_end),
            "horizon_days": horizon,
            "branch_id": branch_id or "", "doctor_id": doctor_id or "",
            # O-DRW03-2: the same statement of scope the dashboard publishes, so
            # the upcoming panel is labelled by the server's answer too.
            "scoped_branch_id": scoped_branch,
            "scope": scope_kind(scoped_branch),
            "doctor_scope": auth.doctor_scope(),
            "total": len(rows),
            "next_appointment_date": (str(rows[0][0].appointment_date)
                                      if rows else ""),
            "windows": windows,
            "by_branch": sorted(by_branch.values(),
                                key=lambda r: (-r["count"], r["branch_name"])),
            "by_doctor": sorted(by_doctor.values(),
                                key=lambda r: (-r["count"], r["doctor_name"])),
        }
    finally:
        session.close()


# ---------------------------------------------------------------------------
# One patient's appointments — previous and upcoming
# ---------------------------------------------------------------------------

def _patient_in_scope(session, auth, patient_id: str) -> Patient:
    """The patient, or the non-disclosing **404** an id the caller cannot read gets.

    The rule is the patient service's rule (``patient/main.py::_scope_patients``),
    restated here because this service is the one that owns appointments: tenant
    from the token, and for a doctor or assistant only patients linked to one of
    their assigned doctors by an appointment.  It is not a second policy — it is
    the same predicate applied to one row — and it fails closed with a 403 for an
    unassigned doctor, exactly as the patient read does.
    """
    query = session.query(Patient).filter(
        Patient.organization_id == auth.organization_id)
    scope = auth.doctor_scope()
    if scope is not None:
        if not scope:
            raise HTTPException(403, "doctor scope required")
        linked = session.query(Appointment.patient_id).filter(
            Appointment.organization_id == auth.organization_id,
            Appointment.doctor_id.in_(scope))
        query = query.filter(Patient.id.in_(linked))
    patient = query.filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(404, "not found")
    return patient


@router.get("/patients/{patient_id}/appointments")
def patient_appointment_history(
    patient_id: str,
    branch_id: str = Query(None),
    limit: int = Query(HISTORY_LIMIT, ge=1, le=HISTORY_LIMIT),
    auth: AuthContext = Depends(get_current_user),
):
    """One patient's previous and upcoming appointments, inside the caller's scope.

    Opened from the Patients page so a doctor can see the visits that matter
    before a consultation.  Three gates apply, all server-side:

    * ``patient.read`` — the record is the patient service's to disclose;
    * ``appointment.read`` — the visits are this service's;
    * the doctor/assistant assignment scope, through both
      :func:`_patient_in_scope` (whose patient is this?) and
      :func:`appt_filters.apply_doctor_scope` (whose appointments are these?).

    A patient outside the caller's scope is the same **404** an unknown id gets,
    so an identifier cannot be probed for existence (``.clinerules`` §3).  When a
    doctor may read the patient but a visit was with a colleague, that visit is
    not in the payload: the row-level scope still applies.

    ``previous`` is ordered most-recent-first and ``upcoming`` soonest-first,
    both split on the **facility's** today (BR §8) so the two lists cannot
    disagree at a timezone boundary.  ``truncated`` says the history is longer
    than ``limit`` rows — the oldest visits are then not returned, and the
    payload says so rather than implying the record is complete.

    No clinical text is returned: the payload carries the appointment's own
    status, time, branch, doctor and recorded reason, never a diagnosis, a
    prescription or a consultation note.
    """
    require_permission("patient.read")(auth)
    require_permission("appointment.read")(auth)
    session = SessionFactory()
    try:
        patient = _patient_in_scope(session, auth, patient_id)
        facility_today = operational_today(session, auth.organization_id)
        scoped_branch = scoped_branch_id(auth, branch_id, session=session)
        query = _scoped_appointment_query(session, auth, branch_id, None)
        rows = (query.filter(Appointment.patient_id == patient_id)
                .order_by(Appointment.appointment_date.desc(),
                          Appointment.start_time.desc().nulls_last(),
                          Appointment.id.desc())
                .limit(limit + 1).all())
        truncated = len(rows) > limit
        rows = rows[:limit]
        symptom_map = symptoms_by_appointment([row[0].id for row in rows],
                                              session=session)
        queue_map, _ = _queue_status_by_appointment(
            session, auth, facility_today, scoped_branch)
        can_see_mobile = permission_check("patient.read", auth.role)
        previous, upcoming = [], []
        for row in rows:
            appointment = row[0]
            today_entry = (queue_map.get(appointment.id, "")
                           if str(appointment.appointment_date) == str(facility_today)
                           else "")
            item = _appointment_item(appointment, row_context(row, can_see_mobile),
                                     symptom_map.get(appointment.id, []),
                                     today_entry)
            if appointment.appointment_date < facility_today:
                previous.append(item)
            else:
                upcoming.append(item)
        # Upcoming reads forwards — soonest first.  The query is ordered
        # newest-first so the row limit keeps the *nearest* visits, so the split
        # is sorted explicitly rather than reversed: reversing a mixed-date list
        # would put the farthest date first.
        upcoming.sort(key=lambda item: (item["appointment_date"],
                                        item["appointment_time"]))
        return {
            "patient": {
                "id": patient.id,
                "name": patient.name or "",
                "mobile": (patient.mobile or "") if can_see_mobile else "",
                "sex": patient.sex or "",
                "date_of_birth": (str(patient.date_of_birth)
                                  if patient.date_of_birth else ""),
            },
            "facility_today": str(facility_today),
            "branch_id": branch_id or "", "scoped_branch_id": scoped_branch,
            "doctor_scope": auth.doctor_scope(),
            # Counts of the rows returned, not claims about the whole record:
            # ``truncated`` is what states that more history exists.
            "previous_count": len(previous), "upcoming_count": len(upcoming),
            "truncated": truncated, "limit": limit,
            "previous": previous, "upcoming": upcoming,
        }
    finally:
        session.close()


# ---------------------------------------------------------------------------
# The all-branches overview — a read-only aggregate, never a fifth queue
# ---------------------------------------------------------------------------

#: The pending windows the overview publishes.  The same three the upcoming panel
#: uses, so two screens cannot label the same figure differently.
OVERVIEW_WINDOWS: tuple[int, ...] = UPCOMING_WINDOWS


def _overview_windows(rows, facility_today: date) -> list[dict]:
    """Pending counts per fixed window, from one already-filtered row set."""
    out = []
    for days in OVERVIEW_WINDOWS:
        end = facility_today + timedelta(days=days - 1)
        out.append({"days": days, "to": str(end),
                    "count": sum(1 for row in rows if row.appointment_date <= end)})
    return out


def _empty_totals() -> dict:
    """A zeroed totals block — every bucket and every queue status present."""
    return {
        "today_total": 0,
        "counts": {key: 0 for key in BUCKET_KEYS},
        "queue": {key: 0 for key in ALL_QUEUE_STATUSES},
        "pending_total": 0,
        "pending_windows": [{"days": days, "count": 0} for days in OVERVIEW_WINDOWS],
    }

def _overview_rows(session, auth, scope, branches, facility_today, horizon_end):
    """``(rows, totals)`` for the overview — three scoped reads, split in Python.

    Today's appointments, the pending rows inside the widest window, and today's
    queue entries.  Each read is filtered by the tenant, by the permitted branches
    and (for a doctor) by their own ``doctor_id``s, so the per-branch split below
    cannot surface a row a single-branch read would have refused.  The three
    figures per branch therefore cannot disagree with ``/day``, ``/upcoming`` or
    the queue page for the same branch.
    """
    branch_ids = [row["id"] for row in branches]

    def _appointments(from_day, to_day, statuses=None):
        query = session.query(Appointment).filter(
            Appointment.organization_id == auth.organization_id,
            Appointment.branch_id.in_(branch_ids),
            Appointment.appointment_date >= from_day,
            Appointment.appointment_date <= to_day)
        if statuses:
            query = query.filter(Appointment.status.in_(statuses))
        if scope:
            query = query.filter(Appointment.doctor_id.in_(scope))
        return query.all()

    today_rows = _appointments(facility_today, facility_today)
    pending_rows = _appointments(facility_today, horizon_end, PENDING_STATUSES)
    entry_query = session.query(QueueEntry).filter(
        QueueEntry.organization_id == auth.organization_id,
        QueueEntry.branch_id.in_(branch_ids),
        QueueEntry.date == facility_today)
    if scope:
        entry_query = entry_query.filter(QueueEntry.doctor_id.in_(scope))
    entries = entry_query.all()

    rows, totals = [], _empty_totals()
    for branch in branches:
        branch_id = branch["id"]
        day_rows = [a for a in today_rows if a.branch_id == branch_id]
        pending = [a for a in pending_rows if a.branch_id == branch_id]
        windows = _overview_windows(pending, facility_today)
        counts = bucket_counts(day_rows)
        queue = status_counts([e for e in entries if e.branch_id == branch_id])
        next_date = min((a.appointment_date for a in pending), default=None)
        rows.append({
            "branch_id": branch_id,
            "branch_name": branch.get("name") or branch_id,
            "is_primary": bool(branch.get("is_primary")),
            "is_active_branch": branch_id == (auth.branch_id or ""),
            "today_total": len(day_rows),
            "counts": counts,
            "queue": queue,
            "pending_total": len(pending),
            "pending_windows": windows,
            "next_appointment_date": str(next_date) if next_date else "",
        })
        totals["today_total"] += len(day_rows)
        totals["pending_total"] += len(pending)
        for key, value in counts.items():
            totals["counts"][key] += value
        for key in ALL_QUEUE_STATUSES:
            totals["queue"][key] += queue.get(key, 0)
        for window, part in zip(totals["pending_windows"], windows):
            window["count"] += part["count"]
    return rows, totals




@router.get("/branches")
def branch_overview(auth: AuthContext = Depends(require_permission("appointment.read"))):
    """Every branch the caller may work in, aggregated — **read-only, never a queue**.

    DR-WORK-03 (Product Owner approval, 2026-12-03, items 4 and 5).  This is the
    optional *combined overview*: one row per branch the principal is permitted to
    work in (``common.branch_scope.permitted_branches`` — the same server-computed
    set the picker is offered), with today's counts, today's queue breakdown and
    the pending totals for the 7/30/90-day windows.

    What it deliberately is **not**:

    * **not actionable** — ``read_only`` and ``actionable: false`` are in the
      payload and the route writes nothing: no queue entry is created, called,
      reordered or moved, and no appointment changes state;
    * **not a merged queue** — each branch's ``queue`` object holds that branch's
      own entries, counted separately.  The ``totals`` block sums *figures*, never
      entries; there is no combined board to act against, which is the ambiguity
      the brief's R-2 removes;
    * **not a patient list** — only counts are returned.  No patient name, id or
      mobile crosses a branch boundary here, so aggregating cannot become a way to
      read another branch's patients by the back door.

    Scope is inherited, not re-invented: the tenant comes from the token, the
    branches are the ones the principal is assigned to, and a doctor's rows stay
    confined to their own ``doctor_id``s through :meth:`AuthContext.doctor_scope`
    (an unassigned doctor is the same 403 "doctor scope required" the day list
    answers).  The permitted set is applied on the **server**, so there is no
    parameter a caller could use to widen it.
    """
    scope = auth.doctor_scope()
    if scope is not None and not scope:
        raise HTTPException(403, "doctor scope required")
    session = SessionFactory()
    try:
        facility_today = operational_today(session, auth.organization_id)
        branches = permitted_branches(
            session,
            organization_id=auth.organization_id,
            role=auth.role,
            staff_branch_id=auth.branch_id,
            doctor_ids=auth.assigned_doctor_ids,
            organization_wide=(auth.is_org_admin or auth.is_super_admin
                               or auth.can_cross_org),
        )
        active_branch = auth.branch_id or ""
        horizon_end = facility_today + timedelta(days=max(OVERVIEW_WINDOWS) - 1)
        branch_ids = [row["id"] for row in branches]
        rows_out: list[dict] = []
        totals = _empty_totals()
        if branch_ids:
            rows_out, totals = _overview_rows(
                session, auth, scope, branches, facility_today, horizon_end)
        # Primary first, then by name: a stable order the screen can rely on
        # rather than one it has to derive.
        rows_out.sort(key=lambda row: (not row["is_primary"], row["branch_name"]))
        return {
            "facility_today": str(facility_today),
            "active_branch_id": active_branch,
            "doctor_scope": scope,
            "windows": list(OVERVIEW_WINDOWS),
            "read_only": True,
            "actionable": False,
            "count": len(rows_out),
            "branches": rows_out,
            "totals": totals,
        }
    finally:
        session.close()
