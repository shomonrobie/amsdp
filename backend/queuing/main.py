"""AMSDP Queue Management Service — BR §24–§31.

PostgreSQL-backed with token safety, position history, walk-in policies,
tenant/branch isolation, and role-based authorization.
"""

from fastapi import FastAPI, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import Optional
from datetime import date as date_type, datetime, timezone
from sqlalchemy.exc import IntegrityError

import logging

from common.database import SessionFactory
from common.models import (QueueEntry, QueueSequence, Appointment, Patient,
                           Doctor, Branch, Organization)
from common.auth import AuthContext, get_current_user, require_permission, branch_accessible
from common.config import get_queue_calling_config
from common.permissions import check as permission_check
from common.permissions import check_granted
from common.audit import record_audit
from common.locations import room_payload
from common.queue_tokens import allocate_daily_token, token_for
from common.timeutil import operational_today
# DR-SCOPE-02 - the queue's status breakdown, shared with the dashboard so the
# two screens cannot publish different counts for the same day.
from common.queue_view import status_counts
from common.log_redaction import install_token_redaction
from common.health import install_health
from common.denial_audit import install_denial_audit
# D-PICK-1: a write whose session branch has been retired is refused (403), and
# installed *before* the denial-audit wrapper so that refusal is recorded.
from common.operating_branch import install_operating_branch_guard

# 2026-11-30 — Include Doctor's Name in Queue Announcements (supersedes
# OD-3 / ANN-007). The resolver lives in its own module so the queuing service
# reads the organization/branch policy in exactly one place.
try:
    from .announcement_policy import (
        policies_for_entries, policy_for_entry, announcement_fields)
except ImportError:
    from announcement_policy import (  # type: ignore
        policies_for_entries, policy_for_entry, announcement_fields)

app = FastAPI(title="AMSDP Queue Management Service")
install_health(app, "queuing")
install_operating_branch_guard(app, "queuing")
# Q-2: every 403/404/422 answered by this service is written to the audit trail.
install_denial_audit(app, "queuing")

try:
    from .display import router as display_router
except ImportError:
    from display import router as display_router
app.include_router(display_router)

# MP-39 / MD-11 — display administration.  The public router above can only
# read; this one can only be reached with ``queue.display.manage``, decides that
# capability itself (so a refusal is audited as ``queue.display.denied``) and
# writes one audit row per change.
try:
    from .displays import router as displays_router
except ImportError:
    from displays import router as displays_router
app.include_router(displays_router)

# Sequence 3 — missed-turn recovery (BR §27A). Kept in its own module so the
# recovery contract stays readable and independently testable.
try:
    from .recovery import router as recovery_router
except ImportError:
    from recovery import router as recovery_router
app.include_router(recovery_router)

# QUE-006 / W2 — server-generated identity for a queue `call` event, and the
# announcement delivery claim that stops two terminals announcing one call.
try:
    from .events import current_call_event
except ImportError:
    from events import current_call_event
try:
    from .announcements import router as announcements_router
except ImportError:
    from announcements import router as announcements_router
app.include_router(announcements_router)

# MP-12 / W3.2 - the staff token slip. The slip is *derived* from a queue entry
# and never allocates a token (`queuing/slip.py`), so mounting it here adds a
# printer, not a second numbering authority. The QR it draws is the existing PQT
# tracking token, issued by `common.tracking_tokens` - the same code the
# standalone issuance route uses.
try:
    from .slip import router as slip_router, may_open_slip
except ImportError:
    from slip import router as slip_router, may_open_slip    # type: ignore
app.include_router(slip_router)

# MP-10 / BR §25 — walk-in placement.  The policy is a facility setting now, so
# the four behaviours live in one audited module (``placement``) instead of
# being re-derived from a per-request parameter on each write path.
try:
    from .placement import place as place_entry
except ImportError:
    from placement import place as place_entry

# MP-09 / BR §28 — priority management.  The flag, the ordering decision and the
# audit trail live in ``priority`` so "priority" cannot mean two different things
# in one service; the queue is still ordered by ``position`` and nothing else.
try:
    from .priority import priority_fields, router as priority_router
except ImportError:
    from priority import priority_fields, router as priority_router
app.include_router(priority_router)

logger = logging.getLogger(__name__)


def _notify(event: str, *args) -> None:
    """Best-effort notification hook (Sequence 3).

    Never raises: a messaging failure must not fail a queue operation, and the
    hook itself opens its own session so nothing leaks into this transaction.
    """
    try:
        from common.notifications import hooks as notification_hooks
        getattr(notification_hooks, event)(*args)
    except Exception:
        logger.warning("notification hook %s failed", event, exc_info=False)


#: Queue actions after which a pending visit reminder must be cancelled.
CLOSING_ACTIONS = ("start_consultation", "complete_consultation",
                   "cancel", "mark_no_show")


@app.on_event("startup")
def _install_security_filters():
    install_token_redaction()

# BR §25: the platform's walk-in placement policies are defined in
# ``common.config`` (imported above) so the config view, the validation and the
# placement itself can never disagree about the approved set.
ACTIVE_STATUSES = ("waiting", "called", "in_consultation", "skipped")

#: Appointment states a patient may be checked in from (owner decision Q3).
#: Mirrors the appointment service's BR §18 lifecycle up to CHECKED_IN; the
#: terminal and post-queue states are refused by the route.
CHECKIN_SOURCES = ("BOOKED", "AWAITING_CONFIRMATION", "CONFIRMED", "CHECKED_IN")


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _entry_to_dict(e, room=None, announcement=None, auth=None):
    """Serialize a queue entry.

    ``room`` is the entry's **appointment location snapshot**, resolved by the
    caller (QUE-006 F4 option R1). It is passed in rather than looked up here so
    a page of entries costs one query instead of one per row, and so no code path
    can accidentally read the doctor's *current* chamber instead of the room the
    patient was told at booking.

    ``announcement`` is the resolved doctor-name announcement policy for this
    entry's organization/branch (2026-11-30, supersedes OD-3 / ANN-007). It is
    resolved by the caller for the same reason ``room`` is: one batched query per
    page, never one per row, and the service decides the policy — a request body
    never can.

    The four room fields are additive and backward compatible. ``room_source``
    is ``'appointment_snapshot'`` only when the snapshot carries an announceable
    room name; walk-ins (no appointment, no capture yet) report ``''`` and the
    announcement correctly degrades to the approved room-less sentence.

    TRIAL MERGE NOTE (QUE-006 integration trial): this function carries **both**
    lineages' additions. The room snapshot (F4, option R1) and the call-event
    identity (W2) are independent and additive — neither reads the other's
    fields, so a caller may pass a room, a call event, or both.
    """
    room = room or {}
    # QUE-006 / W2: the latest `call` event, derived from the persisted status
    # history (queuing/events.py). Published so a browser can deduplicate an
    # announcement on a server-generated identity instead of a local counter,
    # and so the claim endpoint can validate what the client claims.
    event = current_call_event(e.id, e.status_history)
    payload = {"id": e.id, "queue_entry_id": e.id,
        "organization_id": e.organization_id, "branch_id": e.branch_id,
        "doctor_id": e.doctor_id, "date": str(e.date),
        "position": e.position, "token": e.token,
        "patient_id": e.patient_id, "appointment_id": e.appointment_id,
        "entry_source": e.entry_source, "status": e.status,
        "status_history": e.status_history or [],
        "position_history": e.position_history or [],
        # MP-09 / BR §28 — additive priority fields (flag, bounded reason, actor,
        # and the append-only assignment/removal trail).  The queue's ordering is
        # ``position`` — unchanged — so a reader that ignores these fields still
        # sees the correct order.
        **priority_fields(e),
        # Empty for an entry that has never been called.
        "call_event_id": (event or {}).get("call_event_id", ""),
        "call_event_at": (event or {}).get("call_event_at", ""),
        "call_count": (event or {}).get("call_count", 0),
        "notes": e.notes or "", "added_by": e.added_by or "",
        "room_id": room.get("room_id") or "",
        "room_name": room.get("room_name") or "",
        "location_label": room.get("label") or "",
        "room_source": room.get("source") or "",
        # 2026-11-30 — Include Doctor's Name in Queue Announcements: always
        # published, so the browser announces the name only where this facility
        # (or this branch, or the platform) allows it. Additive: a reader that
        # ignores these two fields behaves exactly as before.
        **announcement_fields(announcement),
        "created_at": str(e.created_at) if e.created_at else ""}
    if auth is not None:
        # DR-SCOPE-02: whether *this* caller may open this entry's slip.  Published
        # so the queue page never offers an action the slip route would refuse —
        # the live finding was a slip button on another doctor's entry that
        # answered "not found, or you may not view it".  Additive: a reader that
        # ignores the key behaves exactly as before, and the slip route remains
        # the authority (``queuing/slip.py::_entry_or_404``).
        payload["slip_available"] = bool(may_open_slip(auth, e))
    return payload


def _rooms_for(session, entries):
    """Batch-resolve appointment location snapshots for a page of entries.

    One query for the whole page — the same pattern the existing patient/doctor
    name maps use — so listing N entries never becomes N+1 queries. The snapshot
    read is ``appointments.room_*`` (booking-time truth), never
    ``schedule_sessions`` or ``doctor_branches`` (current truth).
    """
    appt_ids = {e.appointment_id for e in entries if e.appointment_id}
    if not appt_ids:
        return {}
    appts = session.query(Appointment).filter(
        Appointment.id.in_(appt_ids),
        Appointment.organization_id.in_({e.organization_id for e in entries}),
    ).all()
    return {a.id: room_payload(a) for a in appts}


def _room_for_entry(session, entry):
    """Resolve one entry's room for a single-entry action response."""
    if not entry.appointment_id:
        return None
    appt = session.query(Appointment).filter(
        Appointment.id == entry.appointment_id,
        Appointment.organization_id == entry.organization_id,
    ).first()
    return room_payload(appt) if appt else None


def _next_sequence(session, doctor_id: str, day):
    """Return the next atomic daily sequence for a doctor."""
    return allocate_daily_token(session, doctor_id, day)[0]


def _token_for(doctor_id: str, seq: int) -> str:
    return token_for(doctor_id, seq)


def _scoped_entry_or_404(session, auth, entry_id: str):
    entry = session.query(QueueEntry).filter(
        QueueEntry.id == entry_id,
        QueueEntry.organization_id == auth.organization_id,
    ).first()
    if not entry:
        raise HTTPException(404, "queue entry not found")
    # P0-1: enforce branch scope on the entry's *stored* branch.  The
    # authenticated actor must be authorized for that branch; a caller is
    # never allowed to reach another branch's entry by supplying an id.
    if not branch_accessible(auth, entry.branch_id):
        raise HTTPException(404, "queue entry not found")
    return entry


@app.get("/api/v1/queue")
def get_queue(doctor_id: str = Query(...), date: str = Query(...),
              # WPA-1 F-2.6: the live queue is read by every tenant role, and
              # `queue.view` is held by all six — so the declaration costs nothing
              # today and states the intent.  The history read below matches it.
              branch_id: str = Query(None),
              auth: AuthContext = Depends(require_permission("queue.view"))):
    session = SessionFactory()
    try:
        try: day = datetime.strptime(date, "%Y-%m-%d").date()
        except: raise HTTPException(422, "invalid date")
        # RBAC-R3: a doctor or assistant may only view their own assigned
        # doctor's queue.  A caller-supplied doctor_id must match their
        # staff_user.doctor_id assignment; it cannot be used to expand access.
        # When auth.doctor_id is unset (no doctor assignment), fail closed.
        if auth.doctor_scope() is not None:
            if not auth.can_access_doctor(doctor_id):
                raise HTTPException(404, "not found")
        q = session.query(QueueEntry).filter(
            QueueEntry.organization_id == auth.organization_id,
            QueueEntry.doctor_id == doctor_id, QueueEntry.date == day,
            QueueEntry.status.in_(ACTIVE_STATUSES))
        if branch_id:
            # P0-2: validate the caller-supplied branch against authenticated
            # scope.  Reject unauthorized branch selection (non-disclosing
            # 404) so a branch-scoped actor cannot read another branch's queue.
            if not branch_accessible(auth, branch_id):
                raise HTTPException(404, "not found")
            q = q.filter(QueueEntry.branch_id == branch_id)
        elif auth.branch_id and not (auth.is_super_admin or auth.is_org_admin):
            q = q.filter(QueueEntry.branch_id == auth.branch_id)
        entries = q.order_by(QueueEntry.position).all()
        rooms = _rooms_for(session, entries)
        policies = policies_for_entries(session, entries)
        result = [_entry_to_dict(e, rooms.get(e.appointment_id),
                                 policies.get((e.organization_id, e.branch_id)),
                                 auth=auth)
                  for e in entries]
        pnames = {p.id: p.name for p in session.query(Patient).filter(
            Patient.id.in_({e.patient_id for e in entries})).all()}
        dnames = {d.id: d.name for d in session.query(Doctor).filter(
            Doctor.id.in_({e.doctor_id for e in entries})).all()}
        for r in result:
            r["patient_name"] = pnames.get(r["patient_id"], "")
            r["doctor_name"] = dnames.get(r["doctor_id"], "")
        # DR-SCOPE-02: the status breakdown, computed by the same helper the
        # dashboard uses (`common.queue_view.status_counts`), so the two screens
        # cannot disagree about the same doctor, branch and date.  ``waiting`` used
        # to be *len(entries)* — every live status — which is what made the
        # dashboard's "2 waiting" look wrong beside one waiting and one called row.
        counts = status_counts(entries)
        return {"date": date, "branch_id": branch_id, "doctor_id": doctor_id,
                "doctor_name": dnames.get(doctor_id, ""),
                "waiting": counts["waiting"], "active": counts["active"],
                "counts": counts,
                # DR-SCOPE-01: the facility's own day (BR §8), so the screen can
                # open on the day the clinic is actually working instead of the
                # browser's UTC date — which is the previous day between 00:00 and
                # 06:00 in Dhaka and therefore looked like an empty queue.
                "facility_today": str(operational_today(session,
                                                       auth.organization_id)),
                "entries": result}
    finally:
        session.close()

class CheckInRequest(BaseModel):
    appointment_id: str
    branch_id: str = ""
    date: str = ""
    notes: str = ""
    # MP-10: ``walk_in_policy`` / ``position`` are deliberately absent.  A booked
    # patient is placed by the queue, not by the caller; the walk-in policy is a
    # facility setting (BR §25) and no longer travels in a request body.

@app.post("/api/v1/queue/check-in", status_code=201)
def check_in_appointment(data: CheckInRequest,
                          auth: AuthContext = Depends(require_permission("appointment.check_in"))):
    """Check an appointment in: create the queue entry and advance the visit.

    This route changes an appointment's lifecycle status, so it must satisfy the
    same authorization the appointment service demands for a check-in — that is
    owner decision Q3's "equivalent authorization" requirement, and it is why the
    dependency here is ``appointment.check_in`` rather than ``queue.checkin``:

    * ``queue.checkin`` alone is a *queue* capability.  On its own it used to be
      enough to flip an appointment's status from another service, which is the
      same bypass the F-07 finding records for
      ``POST /api/v1/appointments/{id}/check-in``.
    * ``appointment.modify`` (the previous requirement) is a *mutation*
      capability.  A doctor who may check in her own patient must not thereby be
      able to cancel or reschedule anything, and an assistant must not gain
      modify either.

    ``appointment.check_in`` is held by the front desk and administrators, by a
    doctor for their own patients and by an assistant for the doctor(s) they are
    assigned to; the resource-scope checks below enforce exactly that.
    """
    import uuid
    session = SessionFactory()
    try:
        # VS-10: hold the appointment row for the whole check-in, so two staff
        # clicking at once are serialised before the duplicate-entry check.  The
        # partial unique index is the independent database guarantee behind it.
        appt = session.query(Appointment).filter(
            Appointment.id == data.appointment_id,
            Appointment.organization_id == auth.organization_id,
        ).with_for_update().first()
        if not appt:
            raise HTTPException(404, "appointment not found")
        if appt.status in ("CANCELLED", "NO_SHOW", "COMPLETED"):
            raise HTTPException(422, f"cannot check in a {appt.status} appointment")
        dup = session.query(QueueEntry).filter(
            QueueEntry.appointment_id == appt.id,
            QueueEntry.status.in_(ACTIVE_STATUSES)).first()
        if dup:
            raise HTTPException(422, "appointment is already queued")
        # P0-3: the check-in branch is the appointment's stored branch.  A
        # caller may not select another branch by supplying branch_id in the
        # body, and must be authorized for the appointment's branch.
        target_branch = appt.branch_id
        if data.branch_id and data.branch_id != appt.branch_id:
            raise HTTPException(404, "not found")
        if not branch_accessible(auth, target_branch):
            raise HTTPException(404, "not found")
        # C2 / Q3: a doctor or assistant may check in only their own assigned
        # doctor's appointments.  Fail closed when no assignment exists.
        if auth.doctor_scope() is not None:
            if not auth.can_access_doctor(appt.doctor_id):
                raise HTTPException(404, "appointment not found")
        # Q3: the current appointment state is validated before anything is
        # written.  ``CHECKIN_SOURCES`` mirrors the appointment service's BR §18
        # lifecycle (BOOKED / AWAITING_CONFIRMATION / CONFIRMED → CHECKED_IN);
        # the full transition table stays owned by that service.
        if appt.status not in CHECKIN_SOURCES:
            raise HTTPException(422, f"cannot check in a {appt.status} appointment")
        day = appt.appointment_date
        seq = _next_sequence(session, appt.doctor_id, day)
        token = _token_for(appt.doctor_id, seq)
        # MP-10: the queue decides where a booked patient joins it.  The walk-in
        # policy does not apply to an appointment (BR §25 governs walk-ins), so
        # this is the append path — one implementation of "end of queue".
        placement = place_entry(
            session, organization_id=appt.organization_id,
            doctor_id=appt.doctor_id, day=day, entry_source="appointment",
            actor_id=auth.user_id, actor_role=auth.role)
        pos = placement["position"]
        entry = QueueEntry(id=str(uuid.uuid4()),
            organization_id=appt.organization_id,
            branch_id=target_branch,
            doctor_id=appt.doctor_id, date=day, position=pos, token=token,
            patient_id=appt.patient_id, appointment_id=appt.id,
            entry_source="appointment", status="waiting",
            status_history=[{"from": "", "to": "waiting", "actor": auth.user_id, "at": _now_iso()}],
            position_history=[{"from": 0, "to": pos, "actor": auth.user_id, "at": _now_iso()}],
            notes=data.notes, added_by=auth.user_id)
        session.add(entry)
        h = list(appt.status_history or [])
        # The lifecycle is recorded, not skipped: a BOOKED appointment reaches
        # IN_QUEUE through CHECKED_IN, exactly as the appointment service's
        # check-in route records it.  A second, silent single-step jump would let
        # the two entry points disagree about a patient's visit history.
        if appt.status != "CHECKED_IN":
            h.append({"from": appt.status, "to": "CHECKED_IN",
                      "actor": auth.user_id, "at": _now_iso()})
        h.append({"from": "CHECKED_IN", "to": "IN_QUEUE",
                  "actor": auth.user_id, "at": _now_iso()})
        previous_status = appt.status
        appt.status_history = h; appt.status = "IN_QUEUE"
        # The appointment transition is audited from this service too: the trail
        # must show *where* the check-in happened, in the same transaction as the
        # queue entry (Q5/Q3 — a failed queue write leaves neither behind).
        record_audit(session, service="queuing", org_id=auth.organization_id,
                     branch_id=entry.branch_id, action="appointment.status_change",
                     target_type="appointment", target_id=appt.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     before={"status": previous_status},
                     after={"status": "IN_QUEUE"},
                     reason="check-in from appointment service")
        record_audit(session, service="queuing", org_id=auth.organization_id,
                     branch_id=entry.branch_id, action="queue.checkin",
                     target_type="queue_entry", target_id=entry.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     after={"status": "waiting", "position": pos, "token": token},
                     reason="check-in from appointment")
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            raise HTTPException(422, "appointment is already queued")
        result = _entry_to_dict(entry, room_payload(appt),
                                policy_for_entry(session, entry), auth=auth)
        result["patient_name"] = ""
        # Sequence 3: the patient is physically here — cancel the pending
        # reminder and re-plan the reminders of everybody still waiting.
        _notify("on_appointment_closed", appt.id, "checked in to queue")
        _notify("on_queue_changed", entry.organization_id, entry.doctor_id,
                entry.date, "queue check-in")
        return result
    except HTTPException:
        session.rollback(); raise
    except Exception:
        session.rollback(); raise
    finally:
        session.close()


class QueueEnqueueRequest(BaseModel):
    doctor_id: str
    patient_id: str
    branch_id: str = ""
    date: str = ""
    entry_source: str = "walk_in"
    notes: str = ""
    # MP-10: the placement *policy* is a facility setting (BR §25) and is no
    # longer accepted here.  ``position`` is the staff-placement input, and
    # ``arrived_at`` is the arrival instant the first-come rule orders by —
    # omit it and "now" is used, which appends.
    position: Optional[int] = None
    arrived_at: Optional[str] = None

@app.post("/api/v1/queue/enqueue", status_code=201)
def enqueue_patient(data: QueueEnqueueRequest,
                     auth: AuthContext = Depends(require_permission("queue.checkin"))):
    import uuid
    if data.entry_source not in ("walk_in", "extra", "appointment"):
        raise HTTPException(422, f"invalid entry_source: {data.entry_source}")
    session = SessionFactory()
    try:
        # Facility-local day (BR §8), never the UTC date.
        day = operational_today(session, auth.organization_id)
        if data.date:
            try: day = datetime.strptime(data.date, "%Y-%m-%d").date()
            except: raise HTTPException(422, "invalid date")
        patient = session.query(Patient).filter(
            Patient.id == data.patient_id,
            Patient.organization_id == auth.organization_id).first()
        if not patient: raise HTTPException(422, "patient not found")
        doctor = session.query(Doctor).filter(
            Doctor.id == data.doctor_id,
            Doctor.organization_id == auth.organization_id).first()
        if not doctor: raise HTTPException(422, "doctor not found")
        # C2: a doctor or assistant may enqueue only for their own assigned
        # doctor.  Fail closed when no assignment exists.
        if auth.doctor_scope() is not None:
            if not auth.can_access_doctor(data.doctor_id):
                raise HTTPException(404, "doctor not found")
        # RBAC-R1: enforce the caller's branch scope.  A caller-supplied
        # branch_id is validated before use; an unauthorized branch selection
        # is rejected (non-disclosing 404).  The fallback is the caller's own
        # token branch.  The target branch must exist and belong to the
        # caller's organization.
        target_branch = data.branch_id or auth.branch_id or ""
        if not target_branch:
            raise HTTPException(404, "not found")
        branch_row = session.query(Branch).filter(
            Branch.id == target_branch,
            Branch.organization_id == auth.organization_id).first()
        if not branch_row:
            raise HTTPException(404, "not found")
        if not branch_accessible(auth, target_branch):
            raise HTTPException(404, "not found")
        seq = _next_sequence(session, data.doctor_id, day)
        token = _token_for(data.doctor_id, seq)
        # MP-10 / BR §25 — the facility's placement policy decides the position.
        # A refusal (staff placement without a position, or an out-of-range one)
        # is a 422 with the rule that failed; nothing has been written yet.
        org_row = session.query(Organization).filter(
            Organization.id == auth.organization_id).first()
        try:
            placement = place_entry(
                session, organization_id=auth.organization_id,
                doctor_id=data.doctor_id, day=day,
                entry_source=data.entry_source,
                org_config=org_row.config if org_row else None,
                actor_id=auth.user_id, actor_role=auth.role,
                requested_position=data.position, arrived_at=data.arrived_at)
        except ValueError as refusal:
            raise HTTPException(422, str(refusal))
        pos = placement["position"]
        entry = QueueEntry(id=str(uuid.uuid4()),
            organization_id=auth.organization_id,
            branch_id=target_branch,
            doctor_id=data.doctor_id, date=day, position=pos, token=token,
            patient_id=data.patient_id, appointment_id=None,
            entry_source=data.entry_source, status="waiting",
            status_history=[{"from": "", "to": "waiting", "actor": auth.user_id, "at": _now_iso()}],
            position_history=[{"from": 0, "to": pos, "actor": auth.user_id, "at": _now_iso()}],
            notes=data.notes, added_by=auth.user_id)
        session.add(entry)
        record_audit(session, service="queuing", org_id=auth.organization_id,
                     branch_id=entry.branch_id, action="queue.enqueue",
                     target_type="queue_entry", target_id=entry.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     after={"status": "waiting", "position": pos, "token": token,
                            "entry_source": data.entry_source,
                            # MP-10: why this position — policy, pool state and
                            # how many rows the insertion moved (BR §25 audit).
                            "placement": placement},
                     reason=f"enqueue ({data.entry_source})")
        session.commit()
        # Sequence 3: a new patient changes everyone's expected time.
        _notify("on_queue_changed", entry.organization_id, entry.doctor_id,
                entry.date, f"patient enqueued ({data.entry_source})")
        result = _entry_to_dict(entry,
                                announcement=policy_for_entry(session, entry),
                                auth=auth)
        result["patient_name"] = patient.name; result["doctor_name"] = doctor.name
        return result
    except HTTPException:
        session.rollback(); raise
    except Exception:
        session.rollback(); raise
    finally:
        session.close()
# ---------------------------------------------------------------------------
# Queue entry actions (status transitions)
# ---------------------------------------------------------------------------

class QueueAction(BaseModel):
    action: str            # start_consultation | complete_consultation | cancel | mark_no_show | reinsert | call | recall
    reason: str = ""
    actor: str = ""

# Allowed transitions per current status
_TRANSITIONS = {
    "waiting":         ("call", "start_consultation", "cancel", "mark_no_show"),
    # MP-08: `recall` re-calls a patient who has already been called, without
    # pretending the turn was missed. `call` stays refused from `called` (422),
    # so a duplicated or retried `call` request still cannot announce twice.
    "called":          ("recall", "start_consultation", "cancel", "mark_no_show"),
    "in_consultation": ("complete_consultation",),
    "skipped":         ("call", "reinsert", "start_consultation", "cancel"),
    "completed":       (),
    "cancelled":       (),
    "no_show":         (),
}
_NEXT_STATUS = {
    "call": "called", "recall": "called", "start_consultation": "in_consultation",
    "complete_consultation": "completed", "cancel": "cancelled",
    "mark_no_show": "no_show", "reinsert": "waiting",
}


def _granted_capabilities(auth: AuthContext) -> list[str]:
    """Staff-level grants held by the caller (owner decisions Q1/Q4)."""
    return [row["capability"] for row in (auth.capability_grants or [])]


def _doctor_may_call(auth: AuthContext) -> bool:
    """May this caller use the queue ``call``/``recall`` actions as a doctor?

    QUE-006 / DEV-1, owner decision D. ``call`` normally requires
    ``queue.manage``, which the doctor role does not hold. An organization whose
    policy enables ``doctor_queue_calling_enabled`` may let its doctors call
    their **own** patients forward; the own-patient rule is enforced after this
    gate by ``can_access_doctor`` (a foreign entry is a non-disclosing 404), so
    this function only answers the organization-policy half of the question.

    MP-08: ``recall`` shares the rule, because it is the same act repeated for
    the same patient — a doctor who may call once may call again.

    Only the ``doctor`` role is considered: an assistant is deliberately not
    covered, because the decision names doctors. A missing organization row
    fails closed.
    """
    if auth.role != "doctor":
        return False
    session = SessionFactory()
    try:
        org = session.query(Organization).filter(
            Organization.id == auth.organization_id).first()
        if org is None:
            return False
        policy = get_queue_calling_config(org.config, org.facility_type)
        return policy["doctor_queue_calling_enabled"] is True
    finally:
        session.close()


@app.patch("/api/v1/queue/{entry_id}")
def queue_action(entry_id: str, data: QueueAction,
                 auth: AuthContext = Depends(get_current_user)):
    # Consultation actions require the queue.consult permission (doctor+)
    if data.action in ("start_consultation", "complete_consultation"):
        require_permission("queue.consult")(auth)
    elif data.action in ("cancel", "mark_no_show", "reinsert"):
        require_permission("queue.manage")(auth)
    elif data.action in ("call", "recall"):
        # DEV-1 (owner decision D): `queue.manage` remains the rule — it is what
        # the front desk and every administrative role holds — and an
        # organization that enables doctor queue-calling adds its own doctors
        # for their own patients. Nothing else gains the action. MP-08: `recall`
        # is the same permission answer as `call`, not a second capability.
        if not check_granted("queue.manage", auth.role,
                             _granted_capabilities(auth)):
            if not _doctor_may_call(auth):
                raise HTTPException(403, "insufficient permissions")
    else:
        raise HTTPException(422, f"unknown action: {data.action}")

    session = SessionFactory()
    try:
        entry = _scoped_entry_or_404(session, auth, entry_id)
        # RBAC-R3: a doctor or assistant may act only on their own assigned
        # doctor's queue entries.  When auth.doctor_id is unset (no doctor
        # assignment), fail closed.  Applies to all actions, not just
        # consultation.
        if auth.doctor_scope() is not None:
            if not auth.can_access_doctor(entry.doctor_id):
                raise HTTPException(404, "queue entry not found")
        allowed = _TRANSITIONS.get(entry.status, ())
        if data.action not in allowed:
            raise HTTPException(422, f"cannot {data.action} from {entry.status}")
        new_status = _NEXT_STATUS[data.action]
        if data.action == "cancel" and not data.reason:
            raise HTTPException(422, "cancellation reason required")
        sh = list(entry.status_history or [])
        sh.append({"from": entry.status, "to": new_status,
                   "action": data.action, "actor": auth.user_id,
                   "reason": data.reason, "at": _now_iso()})
        entry.status_history = sh
        entry.status = new_status
        # PQT lifecycle: revoke tracking token when consultation starts
        if data.action == "start_consultation" and entry.appointment_id:
            from common.tracking_tokens import revoke_for_appointment
            revoke_for_appointment(session, entry.appointment_id,
                                   reason="consultation started")
        # If consultation complete, mark the related appointment COMPLETED
        if data.action == "complete_consultation" and entry.appointment_id:
            appt = session.query(Appointment).filter(
                Appointment.id == entry.appointment_id).first()
            if appt and appt.status not in ("COMPLETED", "CANCELLED", "NO_SHOW"):
                h = list(appt.status_history or [])
                h.append({"from": appt.status, "to": "COMPLETED",
                          "actor": auth.user_id, "at": _now_iso()})
                appt.status_history = h; appt.status = "COMPLETED"
        record_audit(session, service="queuing", org_id=auth.organization_id,
                     branch_id=entry.branch_id, action=f"queue.{data.action}",
                     target_type="queue_entry", target_id=entry.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     before={"status": sh[-1]["from"] if sh else ""},
                     after={"status": new_status}, reason=data.reason)
        session.commit()
        # Sequence 3: a served/cancelled visit needs no reminder; any queue
        # change re-plans the reminders of patients still waiting.
        if data.action in CLOSING_ACTIONS and entry.appointment_id:
            _notify("on_appointment_closed", entry.appointment_id,
                    f"queue {data.action}")
        _notify("on_queue_changed", entry.organization_id, entry.doctor_id,
                entry.date, f"queue {data.action}")
        return _entry_to_dict(entry, _room_for_entry(session, entry),
                              policy_for_entry(session, entry), auth=auth)
    except HTTPException:
        session.rollback(); raise
    except Exception:
        session.rollback(); raise
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Manual reorder — preserves tokens, records position history
# ---------------------------------------------------------------------------

class QueueReorder(BaseModel):
    entry_ids: list[str]
    reason: str = ""
    actor: str = ""

@app.post("/api/v1/queue/reorder")
def reorder_queue(data: QueueReorder,
                  auth: AuthContext = Depends(require_permission("queue.reorder"))):
    session = SessionFactory()
    try:
        entries = session.query(QueueEntry).filter(
            QueueEntry.id.in_(data.entry_ids),
            QueueEntry.organization_id == auth.organization_id).all()
        by_id = {e.id: e for e in entries}
        if len(by_id) != len(data.entry_ids):
            raise HTTPException(422, "one or more entries not found in scope")
        # P0-5: validate queue homogeneity — every entry must belong to the
        # same authorized branch/doctor/date queue context, and the caller
        # must be authorized for that branch.  Reject mixed-queue or
        # unauthorized entries; raise before any mutation so an invalid
        # reorder is never partially applied.
        queue_context = None
        for eid in data.entry_ids:
            entry = by_id[eid]
            if entry.status not in ACTIVE_STATUSES:
                raise HTTPException(422, f"entry {eid} is not in a reorderable state")
            if not branch_accessible(auth, entry.branch_id):
                raise HTTPException(404, "queue entry not found")
            # C2: a doctor or assistant may reorder only their own assigned
            # doctor's entries.
            if auth.doctor_scope() is not None:
                if not auth.can_access_doctor(entry.doctor_id):
                    raise HTTPException(404, "queue entry not found")
            key = (entry.branch_id, entry.doctor_id, entry.date)
            if queue_context is None:
                queue_context = key
            elif key != queue_context:
                raise HTTPException(
                    422, "entries must belong to the same branch, doctor and date")
        for idx, eid in enumerate(data.entry_ids, start=1):
            entry = by_id[eid]
            if entry.position != idx:
                ph = list(entry.position_history or [])
                ph.append({"from": entry.position, "to": idx,
                           "actor": auth.user_id, "reason": data.reason,
                           "at": _now_iso()})
                old_pos = entry.position
                entry.position_history = ph
                entry.position = idx
                record_audit(session, service="queuing", org_id=auth.organization_id,
                             branch_id=entry.branch_id, action="queue.reorder",
                             target_type="queue_entry", target_id=entry.id,
                             actor_id=auth.user_id, actor_role=auth.role,
                             before={"position": old_pos}, after={"position": idx},
                             reason=data.reason)
        session.commit()
        seen = set()
        for e in entries:
            key = (e.doctor_id, e.date)
            if key in seen:
                continue
            seen.add(key)
            # Sequence 3: manual reordering moves everybody's expected time.
            _notify("on_queue_changed", e.organization_id, e.doctor_id, e.date,
                    "manual reorder")
        return {"reordered": len(data.entry_ids), "matched": len(entries)}
    except HTTPException:
        session.rollback(); raise
    except Exception:
        session.rollback(); raise
    finally:
        session.close()


# ---------------------------------------------------------------------------
# History (all statuses for a doctor/date)
# ---------------------------------------------------------------------------

@app.get("/api/v1/queue/history")
def queue_history(doctor_id: str = Query(...), date: str = Query(...),
                  status: str = Query(None), branch_id: str = Query(None),
                  # WPA-1 F-2.6: a history read is a queue read.
                  auth: AuthContext = Depends(require_permission("queue.view"))):
    session = SessionFactory()
    try:
        try: day = datetime.strptime(date, "%Y-%m-%d").date()
        except: raise HTTPException(422, "invalid date")
        # RBAC-R3: doctor/assistant may only view their own assigned doctor's
        # queue history.  When auth.doctor_id is unset (no doctor assignment),
        # fail closed.
        if auth.doctor_scope() is not None:
            if not auth.can_access_doctor(doctor_id):
                raise HTTPException(404, "not found")
        q = session.query(QueueEntry).filter(
            QueueEntry.organization_id == auth.organization_id,
            QueueEntry.doctor_id == doctor_id, QueueEntry.date == day)
        if status: q = q.filter(QueueEntry.status == status)
        if branch_id:
            # C1: validate the caller-supplied branch against authenticated
            # scope.  Reject unauthorized branch selection (non-disclosing
            # 404).  The branch must exist and belong to the caller's
            # organization -- org_admin cannot select a branch in another
            # tenant merely because branch_accessible() permits any branch.
            branch_row = session.query(Branch).filter(
                Branch.id == branch_id,
                Branch.organization_id == auth.organization_id,
            ).first()
            if not branch_row or not branch_accessible(auth, branch_id):
                raise HTTPException(404, "not found")
            q = q.filter(QueueEntry.branch_id == branch_id)
        elif not auth.is_super_admin and not auth.is_org_admin and auth.branch_id:
            # C1: branch-scoped users restricted to their token branch when
            # branch_id is omitted.
            q = q.filter(QueueEntry.branch_id == auth.branch_id)
        entries = q.order_by(QueueEntry.position).all()
        rooms = _rooms_for(session, entries)
        policies = policies_for_entries(session, entries)
        return [_entry_to_dict(e, rooms.get(e.appointment_id),
                               policies.get((e.organization_id, e.branch_id)),
                               auth=auth)
                for e in entries]
    finally:
        session.close()
        session.close()