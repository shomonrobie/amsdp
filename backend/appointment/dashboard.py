"""AMSDP dashboard aggregate endpoints (read-only, real DB counts).

**Q-2 — two different populations, two different names.**  The payload carries
both counts and they are not interchangeable:

* ``queue_length`` counts **live queue entries** (``queue_entries`` rows in an
  active state for the day) — the people actually standing in the room.  This is
  the figure anything labelled *Waiting* must show, because it is the same
  population the public board displays.  A walk-in enqueued without an
  appointment row (``queuing.enqueue_patient`` stores ``appointment_id=NULL``)
  raises ``queue_length`` and moves no appointment status.
* ``in_queue`` counts **appointment records** whose status is ``IN_QUEUE`` — a
  booking-state tally.  It can never exceed the number of appointments, and it
  says nothing about who is present.

The two therefore differ by exactly the appointment-less walk-ins, which is why
the dashboard shows *both*, each with its own label (Product Owner decision Q-2,
25 November 2026).  Do not alias one to the other.

**DR-SCOPE-02 — "Waiting" means waiting.**  Live verification on 2026-12-03 found
the tile labelled *Waiting* reading 2 while the queue page showed one ``waiting``
and one ``called`` entry.  The count was not wrong: ``queue_length`` is every live
entry, and the label named only one of them.  The payload now carries
``queue`` — one count per queue status, produced by
:func:`common.queue_view.status_counts` — so:

* ``queue.waiting`` is the only figure labelled **Waiting**;
* ``queue.called``, ``queue.in_consultation`` and ``queue.skipped`` are published
  beside it, by name;
* ``queue.active`` is ``queue_length`` — the board's population — and is labelled
  as such, never as "waiting";
* ``checked_in`` remains an **appointment** count (status ``CHECKED_IN``): present
  in the facility but not yet in the queue.  It is not a queue figure.

A completed consultation leaves the queue (``completed``) and is never counted in
``queue.active`` or ``queue.waiting``.
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from datetime import datetime, timezone, timedelta
from sqlalchemy import func

from common.database import SessionFactory
from common.models import Appointment, QueueEntry, AuditEvent
from common.auth import (AuthContext, get_current_user,
                         require_permission)
# DR-SCOPE-02 — one queue definition, shared with the queue page.  The status
# list and the counting previously lived here *and* in ``queuing/main.py``, which
# is how the dashboard could label four statuses "Waiting" while the queue page
# showed the four rows by name.
from common.queue_view import ACTIVE_QUEUE_STATUSES, status_counts
# DR-WORK-01: the day list a tile opens is counted by this same helper, so a
# tile reading 4 opens a list of 4.  The inline status→bucket mapping that used
# to live here is now ``common.appointment_view`` — one definition, two screens.
from common.appointment_view import bucket_counts
from common.timeutil import operational_today
# DR-WORK-01: the branch decision is shared with the day list (and with
# ``appt_filters.apply_branch_scope``), so the two screens cannot answer a
# branch question differently.
try:                                                  # package import
    from .appt_filters import scoped_branch_id, scope_kind
except ImportError:                                   # pragma: no cover - direct
    from appt_filters import scoped_branch_id, scope_kind   # type: ignore


router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])

#: Entry states that still occupy the queue, and therefore count towards
#: ``queue_length``: waiting, called, in consultation, and skipped-but-present.
#: A completed or cancelled entry has left the queue and is excluded.  ``skipped``
#: stays in because the patient is still in the room awaiting a decision (Q-2).
#: DR-SCOPE-02: the list now comes from ``common.queue_view`` rather than being
#: retyped here, so the queue page and this module cannot drift apart.
QUEUE_ACTIVE = list(ACTIVE_QUEUE_STATUSES)


def _scoped_branch(auth: AuthContext, branch_id: str, session=None) -> str:
    """The branch this read is confined to — derived from the token (§3).

    The decision itself is :func:`appt_filters.scoped_branch_id`, shared with the
    work-list day read and consistent with ``apply_branch_scope``: a named branch
    must be one the caller holds (a foreign one is the non-disclosing 404
    ``require_branch_access`` gives); when the caller names none, a branch-scoped
    principal is **narrowed to its own branch** rather than widened to the
    organization; an organization-wide principal keeps the organization-wide
    view.  The dashboard used to answer an organization-wide count to a
    receptionist who simply omitted ``branch_id``, which is the same defect the
    reports route fixed with ``scoped_branch``.

    O-DRW03-2 (Product Owner approval, 2026-12-04): an organization-wide principal
    is now answered **organization-wide by default** — the whole organization is
    the scope a dashboard opens on for ``org_admin``, and naming one branch
    narrows it.  The supplied ``session`` also proves that a *named* branch
    belongs to this organization, so another tenant's branch is the same
    non-disclosing 404 an unknown id gets instead of a `200` full of zeros.
    """
    return scoped_branch_id(auth, branch_id, session=session)


def _doctor_ids(auth: AuthContext, doctor_id: str):
    """The doctor ids this read is confined to, or ``None`` (DR-SCOPE-01).

    BR §7.4/§7.5/§8.5: a doctor reads their own day, an assistant reads the day of
    the doctor(s) they are assigned to.  Every other role keeps the branch or
    organization view.  An unassigned doctor is a 403 (they may read no day at
    all); another doctor's id is the same non-disclosing 404 an unknown id gets.
    """
    scope = auth.doctor_scope()
    if scope is None:
        return [doctor_id] if doctor_id else None
    if not scope:
        raise HTTPException(403, "doctor scope required")
    if doctor_id and doctor_id not in scope:
        raise HTTPException(404, "not found")
    return scope


@router.get("/today")
def dashboard_today(doctor_id: str = Query(None), branch_id: str = Query(None),
                    date: str = Query(None),
                    auth: AuthContext = Depends(get_current_user)):
    """The day's figures for one organization, optionally one branch/doctor.

    ``date`` (MP-22) is the dashboard's date selector: a ``YYYY-MM-DD`` day in
    the **facility** calendar.  It defaults to the facility's operational today
    (BR §8) rather than the server's UTC date, and an unparseable value is a 422
    rather than a silent fallback — a dashboard that quietly answers about a
    different day than the one asked for is worse than one that refuses.

    ``queue_length`` and ``in_queue`` answer different questions (Q-2): live
    queue entries versus appointment rows whose status is ``IN_QUEUE``.  The
    module docstring says which label each may carry.

    DR-SCOPE-01: both scopes come from the token.  A doctor's day is their own
    (BR §7.4 — every tile, the queue panel and the per-doctor roster), an
    assistant's is the day of the doctor(s) they are assigned to (BR §7.5), and a
    branch-scoped caller is confined to their branch even when the query names
    none.  The live finding was Dr Anwar's dashboard showing every doctor's
    bookings because nothing here asked whose day it was.
    """
    session = SessionFactory()
    try:
        scoped_branch = _scoped_branch(auth, branch_id, session=session)
        doctor_ids = _doctor_ids(auth, doctor_id)
        # Facility-local day (BR §8), never the UTC date.
        facility_today = operational_today(session, auth.organization_id)
        if date:
            try:
                today = datetime.strptime(date, "%Y-%m-%d").date()
            except ValueError:
                raise HTTPException(422, "date must use YYYY-MM-DD")
            # ``strptime`` accepts unpadded fields ('2026-1-5'), which would make
            # the selector's contract wider than the documented YYYY-MM-DD and let
            # an ambiguous string through.  The round-trip pins the exact form.
            if today.isoformat() != date:
                raise HTTPException(422, "date must use YYYY-MM-DD")
        else:
            today = facility_today
        q = session.query(Appointment).filter(
            Appointment.organization_id == auth.organization_id,
            Appointment.appointment_date == today)

        if doctor_ids: q = q.filter(Appointment.doctor_id.in_(doctor_ids))
        if scoped_branch: q = q.filter(Appointment.branch_id == scoped_branch)
        rows = q.all()

        # DR-WORK-01: one counting rule, shared with the day list this tile opens
        # (``common.appointment_view.bucket_counts``).  The bucket vocabulary and
        # the zero-filling are identical to the inline mapping this replaced.
        counts = bucket_counts(rows)
        walk_ins = sum(1 for a in rows if a.booking_source == "walk_in")

        qq = session.query(QueueEntry).filter(
            QueueEntry.organization_id == auth.organization_id,
            QueueEntry.date == today)
        if doctor_ids: qq = qq.filter(QueueEntry.doctor_id.in_(doctor_ids))
        if scoped_branch: qq = qq.filter(QueueEntry.branch_id == scoped_branch)
        # DR-SCOPE-02: read the day's entries once and count them by status, with
        # the same helper the queue page uses (``common.queue_view``).  The figures
        # the screens publish are therefore the *same numbers*, not two queries that
        # happen to agree today:
        #   queue.waiting           entries in status ``waiting`` only
        #   queue.called            entries in status ``called``
        #   queue.in_consultation   entries being seen
        #   queue.skipped           present, awaiting a recovery decision
        #   queue.active            the four above — the board's population
        #   queue.completed         consultations finished today
        # ``queue_length`` keeps its Q-2 meaning (the active population) for
        # existing clients, but it is no longer the figure shown as "Waiting".
        queue_counts = status_counts(qq.all())
        queue_length = queue_counts["active"]

        # Per-doctor rows come from the same scoped population, so a doctor's
        # roster can only ever list the doctors that doctor may read (themselves).
        doc_q = session.query(Appointment.doctor_id, func.count()).filter(
            Appointment.organization_id == auth.organization_id,
            Appointment.appointment_date == today)
        if doctor_ids: doc_q = doc_q.filter(Appointment.doctor_id.in_(doctor_ids))
        if scoped_branch: doc_q = doc_q.filter(Appointment.branch_id == scoped_branch)
        doc_rows = doc_q.group_by(Appointment.doctor_id).all()

        return {
            "date": str(today), "facility_today": str(facility_today),
            "branch_id": branch_id, "scoped_branch_id": scoped_branch,
            # O-DRW03-2: what the figures actually cover, stated by the server so
            # the screen can label the active scope from the answer itself.  An
            # organization-wide principal that named no branch is answered for
            # the whole organization — this is the field that says so.
            "scope": scope_kind(scoped_branch),
            "doctor_id": doctor_id,
            # DR-SCOPE-01: the doctor ids the figures are confined to (``None``
            # for a branch/organization-wide reader).  The screen uses it to say
            # whose day it is showing instead of implying it is everyone's.
            "doctor_scope": doctor_ids,
            "scheduled": counts["scheduled"], "confirmed": counts["confirmed"],
            "checked_in": counts["checked_in"], "in_queue": counts["in_queue"],
            "in_consultation": counts["in_consultation"],
            "completed": counts["completed"], "cancelled": counts["cancelled"],
            "no_show": counts["no_show"], "rescheduled": counts["rescheduled"],
            "walk_ins": walk_ins, "queue_length": queue_length, "total": len(rows),
            # DR-SCOPE-02: the per-status breakdown the queue page also publishes.
            "queue": queue_counts,
            "per_doctor": [{"doctor_id": d, "count": c} for d, c in doc_rows],
        }
    finally:
        session.close()

@router.get("/period")
def dashboard_period(from_date: str = Query(...), to_date: str = Query(...),
                     doctor_id: str = Query(None), branch_id: str = Query(None),
                     auth: AuthContext = Depends(get_current_user)):
    """Aggregate figures for a period, inside the caller's branch and doctor scope.

    DR-SCOPE-01: the same two scopes ``/today`` applies.  Before this, a doctor's
    period figures counted every doctor's appointments in the branch, and a
    branch-scoped receptionist omitting ``branch_id`` was answered for the whole
    organization.
    """
    session = SessionFactory()
    try:
        scoped_branch = _scoped_branch(auth, branch_id, session=session)
        doctor_ids = _doctor_ids(auth, doctor_id)
        try:
            d0 = datetime.strptime(from_date, "%Y-%m-%d").date()
            d1 = datetime.strptime(to_date, "%Y-%m-%d").date()
        except Exception:
            raise HTTPException(422, "dates must use YYYY-MM-DD")
        if d0 > d1:
            raise HTTPException(422, "from_date must be <= to_date")
        q = session.query(Appointment).filter(
            Appointment.organization_id == auth.organization_id,
            Appointment.appointment_date >= d0, Appointment.appointment_date <= d1)
        if doctor_ids: q = q.filter(Appointment.doctor_id.in_(doctor_ids))
        if scoped_branch: q = q.filter(Appointment.branch_id == scoped_branch)
        rows = q.all()
        total = len(rows)
        status_counts = {}
        for a in rows:
            status_counts[a.status] = status_counts.get(a.status, 0) + 1
        completed = status_counts.get("COMPLETED", 0)
        cancelled = status_counts.get("CANCELLED", 0)
        no_show = status_counts.get("NO_SHOW", 0)
        completion_rate = round(completed / total * 100, 1) if total else 0.0
        no_show_rate = round(no_show / total * 100, 1) if total else 0.0
        cancel_rate = round(cancelled / total * 100, 1) if total else 0.0

        qw = session.query(QueueEntry).join(Appointment, QueueEntry.appointment_id == Appointment.id).filter(
            Appointment.organization_id == auth.organization_id,
            Appointment.appointment_date >= d0, Appointment.appointment_date <= d1,
            QueueEntry.status == "completed")
        if doctor_ids: qw = qw.filter(Appointment.doctor_id.in_(doctor_ids))
        if scoped_branch: qw = qw.filter(Appointment.branch_id == scoped_branch)
        waits = []
        for e in qw.all():
            created = e.created_at
            done = None
            for h in (e.status_history or []):
                if h.get("to") == "completed": done = h.get("at")
            if created and done:
                try:
                    t1 = created if created.tzinfo else created.replace(tzinfo=timezone.utc)
                    t2 = datetime.fromisoformat(done.replace("Z", "+00:00"))
                    if t2.tzinfo is None: t2 = t2.replace(tzinfo=timezone.utc)
                    waits.append(max((t2 - t1).total_seconds(), 0) / 60.0)
                except Exception:
                    pass
        avg_wait_min = round(sum(waits) / len(waits), 1) if waits else None

        return {"from": from_date, "to": to_date, "total": total,
            "status_counts": status_counts,
            "completed": completed, "cancelled": cancelled, "no_show": no_show,
            "completion_rate": completion_rate, "no_show_rate": no_show_rate,
            "cancel_rate": cancel_rate, "avg_wait_minutes": avg_wait_min,
            "walk_in_total": sum(1 for a in rows if a.booking_source == "walk_in")}
    finally:
        session.close()


@router.get("/audit")
def dashboard_audit(action: str = Query(None), target_type: str = Query(None),
                    actor_id: str = Query(None), branch_id: str = Query(None),
                    from_date: str = Query(None), to_date: str = Query(None),
                    limit: int = Query(100, ge=1, le=500),
                    auth: AuthContext = Depends(require_permission("audit.read"))):
    """Recent audit events for the caller's branch, for the dashboard panel.

    DR-SCOPE-01: this route required authentication only, so **any** signed-in
    user — a doctor, an assistant, a receptionist — could read the organization's
    audit trail, including role changes, staff and permission events.  BR §40 and
    the §8 matrix make the trail an administrative read (``audit.read``, held by
    branch_admin, org_admin and the platform administrator), so the capability is
    now required.  The branch is derived from the token when none is named, so a
    branch-scoped reader cannot answer the whole organization by omitting it.
    """
    session = SessionFactory()
    try:
        scoped_branch = _scoped_branch(auth, branch_id, session=session)
        q = session.query(AuditEvent).filter(
            AuditEvent.organization_id == auth.organization_id)
        if action: q = q.filter(AuditEvent.action == action)
        if target_type: q = q.filter(AuditEvent.target_type == target_type)
        if actor_id: q = q.filter(AuditEvent.actor_id == actor_id)
        if scoped_branch: q = q.filter(AuditEvent.branch_id == scoped_branch)
        if from_date:
            try: q = q.filter(AuditEvent.timestamp >= datetime.strptime(from_date, "%Y-%m-%d"))
            except Exception: pass
        if to_date:
            try: q = q.filter(AuditEvent.timestamp < (datetime.strptime(to_date, "%Y-%m-%d") + timedelta(days=1)))
            except Exception: pass
        events = q.order_by(AuditEvent.timestamp.desc()).limit(limit).all()
        return [{"id": e.id, "service": e.service, "action": e.action,
            "target_type": e.target_type, "target_id": e.target_id,
            "actor_id": e.actor_id, "actor_role": e.actor_role or "",
            "organization_id": e.organization_id, "branch_id": e.branch_id,
            "before": e.before, "after": e.after,
            "reason": e.reason or "",
            "timestamp": str(e.timestamp) if e.timestamp else ""} for e in events]
    finally:
        session.close()