"""A doctor's schedule-change request and its review — DR-WORK-04.

What this module owns
---------------------
* the write surface a **doctor** needs: file a request, read the requests of a
  schedule, withdraw one that has not been decided;
* the write surface a **reviewer** needs: see the queue, preview the affected
  appointments, approve or reject with an auditable decision;
* the audit events ``schedule.request_submitted``, ``schedule.request_approved``,
  ``schedule.request_rejected`` and ``schedule.request_withdrawn``, plus the
  ordinary ``schedule.blocked`` event for the block an approval creates;
* **not** a second definition of availability.  Approval writes one
  ``schedule_blocks`` row through the same rules MP-16 already enforces, so the
  published availability (``scheduling.main.available-slots``) and the booking
  guard in ``appointment`` see it at once and cannot disagree with the request.

What it deliberately does not do
--------------------------------
**It never touches an appointment.**  No cancellation, no transfer, no
reschedule, no status change (BR §13.7, BR §19.6, and the work order's rule 6).
An approval adds unavailability; the appointments already booked inside it are
*reported* so the desk can act on them deliberately through the routes that
already exist and already audit.  Silently cancelling a patient's appointment
because a doctor asked for leave would be exactly the kind of side effect this
project forbids.

Authorisation
-------------
``schedule.request`` files and withdraws; ``schedule.approve`` reviews.  The
second is held by the administrative roles through the ``schedule.*`` namespace
and **not** by a doctor, so no role can both ask and grant.  Every route takes
the organization from the token, then the branch from the schedule row, then the
doctor from the schedule row — never from the body — so a request cannot be
filed for a colleague, another branch or another tenant.  A schedule outside the
caller's branch or doctor scope is the same non-disclosing **404** an unknown id
gets (``.clinerules`` §3).

The impact gate
---------------
``GET …/impact`` shows the reviewer exactly which appointments an approval would
sit on top of.  ``POST …/approve`` requires ``acknowledge_impact`` — the count
the reviewer was shown — and recomputes it server-side inside a
``SELECT … FOR UPDATE`` transaction.  A mismatch is a **409**, never a silent
approval of a consequence set nobody looked at.  That is rule 5 of the work order
made mechanical rather than advisory.
"""

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError

from common.audit import record_audit
from common.auth import (
    AuthContext, branch_accessible, require_permission,
)
from common.database import SessionFactory
from common.models import Appointment, ScheduleBlock, ScheduleChangeRequest
from common.schedule_blocks import covers, window_label
from common.schedule_requests import (
    APPROVED, ERRORS, OCCUPYING_STATUSES, PENDING, REJECTED, REQUEST_TYPES,
    STATUSES, WITHDRAWN, block_reason, enforceable, impact_summary,
    is_duplicate, parse_date, type_label, validate_decision, validate_request,
    windows_overlap,
)

router = APIRouter()

SERVICE = "scheduling"

#: Filing and withdrawing.  Held by a doctor, and by every administrative role
#: through the ``schedule.*`` namespace.
REQUEST_CAPABILITY = "schedule.request"

#: Reviewing.  Held by the administrative roles only — a doctor does not hold it,
#: so no role can both ask and grant.
REVIEW_CAPABILITY = "schedule.approve"

#: The block-creation status an approval writes (``common.schedule_blocks``).
ACTIVE_BLOCK = "active"

#: How many affected appointments the preview lists in full.  The count is always
#: complete; the list is bounded so a year-long leave request cannot return tens
#: of thousands of rows to a browser.
MAX_IMPACT_ROWS = 50

try:                                            # package import (the suite)
    from .blocks import block_dict, scoped_schedule
except ImportError:                             # script-mode import (the image)
    from blocks import block_dict, scoped_schedule  # type: ignore


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class RequestCreate(BaseModel):
    """A filed request.  Scope is never a body field.

    ``branch_id``, ``doctor_id`` and ``organization_id`` are taken from the
    schedule the route addresses, because a body that named a doctor could file
    leave for a colleague who never asked (the same reasoning
    ``scheduling/blocks.create_block`` states).
    """

    request_type: str
    start_date: str
    end_date: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    reason: str


class ApprovalIn(BaseModel):
    """An approval, and the consequence the reviewer was shown.

    ``acknowledge_impact`` is **required** on purpose: an approval that did not
    name a count cannot have read the preview, and the route refuses rather than
    assuming zero.
    """

    acknowledge_impact: int
    reason: Optional[str] = ""


class DecisionIn(BaseModel):
    """A rejection or a withdrawal.  A rejection must state why."""

    reason: Optional[str] = ""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _refusal(code: str, status: int = 422, detail: str = "") -> HTTPException:
    """A machine-readable refusal: ``<code>: <sentence>``.

    The prefix is what the browser maps to a caption in the user's language
    (the same convention as ``late_cancellation_requires_capability``); the
    sentence — the code's default, or a caller-supplied one that carries the
    numbers — is what an operator reads in the denial audit.
    """
    text = detail or ERRORS.get(code, code)
    return HTTPException(status, f"{code}: {text}")


def request_dict(row: ScheduleChangeRequest) -> dict:
    """The canonical request payload — no field invented, window never guessed."""
    return {
        "id": row.id,
        "organization_id": row.organization_id,
        "branch_id": row.branch_id,
        "schedule_id": row.schedule_id,
        "doctor_id": row.doctor_id,
        "doctor_name": row.doctor.name if row.doctor else "",
        "request_type": row.request_type or "",
        "type_label": type_label(row.request_type),
        "start_date": str(row.start_date) if row.start_date else "",
        "end_date": str(row.end_date) if row.end_date else "",
        "start_time": row.start_time or "",
        "end_time": row.end_time or "",
        "whole_day": not (row.start_time or row.end_time),
        "window_label": window_label(row.start_time, row.end_time),
        "reason": row.reason or "",
        "status": row.status or PENDING,
        "requested_by": row.requested_by or "",
        "requested_at": str(row.requested_at) if row.requested_at else "",
        "decided_by": row.decided_by or "",
        "decided_at": str(row.decided_at) if row.decided_at else "",
        "decision_reason": row.decision_reason or "",
        "applied_block_id": row.applied_block_id or "",
        "impact": row.impact_snapshot or {},
    }


def scoped_request(session, auth: AuthContext,
                   request_id: str) -> ScheduleChangeRequest:
    """The request this caller may see, or a non-disclosing 404.

    Tenant first, then branch, then doctor scope — the same order
    ``scheduling.blocks.scoped_schedule`` uses, so an unknown id, another
    tenant's id and a colleague's id are byte-identical answers.
    """
    row = session.query(ScheduleChangeRequest).filter(
        ScheduleChangeRequest.id == request_id,
        ScheduleChangeRequest.organization_id == auth.organization_id).first()
    if row is None or not branch_accessible(auth, row.branch_id):
        raise HTTPException(404, "not found")
    if not auth.may_read_doctor(row.doctor_id):
        raise HTTPException(404, "not found")
    return row


def affected_appointments(session, row: ScheduleChangeRequest) -> list:
    """The appointments an approval would sit on top of.

    Read with the **same** overlap rule a block uses
    (``common.schedule_blocks.covers``): the request row carries the very
    attributes that function reads, so "which bookings does this cover" has one
    definition in the tree rather than a second, subtly different one here.  A
    whole-day request covers every booking on its dates; a window covers the
    bookings that overlap it, and a booking ending exactly when the window starts
    is not covered — which is what ``available-slots`` would publish too.
    """
    if row.start_date is None or row.end_date is None:
        return []
    rows = session.query(Appointment).filter(
        Appointment.organization_id == row.organization_id,
        Appointment.doctor_id == row.doctor_id,
        Appointment.appointment_date >= row.start_date,
        Appointment.appointment_date <= row.end_date,
        Appointment.status.in_(OCCUPYING_STATUSES)).order_by(
            Appointment.appointment_date, Appointment.start_time).all()
    return [appointment for appointment in rows
            if covers(row, appointment.appointment_date,
                      appointment.start_time, None)]


def _row_payload(appointment) -> dict:
    """One affected appointment as the reviewer sees it (no clinical data)."""
    return {
        "id": appointment.id,
        "date": str(appointment.appointment_date),
        "start_time": appointment.start_time or "",
        "status": appointment.status,
        "patient_name": appointment.patient.name if appointment.patient else "",
        "branch_id": appointment.branch_id,
    }


def _impact_payload(session, row: ScheduleChangeRequest) -> dict:
    """The preview: counts, the enforcement answer, and the rows themselves.

    ``impact_summary`` keeps ids rather than identities, so the stored snapshot
    stays minimal (BR §41).  The listing below adds the patient's name for the
    reviewer — the caller already holds ``patient.read`` or holds no branch scope
    in the first place — because a booking cannot be acted on by id alone.
    """
    appointments = affected_appointments(session, row)
    listed = [_row_payload(appointment)
              for appointment in appointments[:MAX_IMPACT_ROWS]]
    return {
        "impact": impact_summary([_row_payload(appointment)
                                  for appointment in appointments]),
        "appointments": listed,
        "listed": len(listed),
        "total": len(appointments),
        "enforceable": enforceable(row.start_date, row.end_date),
        "rule": "approving does not cancel, move or reschedule any of these "
                "appointments; it only stops new bookings inside the window",
    }


def _pending_for_doctor(session, row_org_id: str, doctor_id: str) -> list:
    """This doctor's other pending requests, as plain interval dicts."""
    rows = session.query(ScheduleChangeRequest).filter(
        ScheduleChangeRequest.organization_id == row_org_id,
        ScheduleChangeRequest.doctor_id == doctor_id,
        ScheduleChangeRequest.status == PENDING).all()
    return [{"id": other.id,
             "request_type": other.request_type,
             "start_date": other.start_date,
             "end_date": other.end_date,
             "start_time": other.start_time,
             "end_time": other.end_time} for other in rows]


def _date_filter(value, field: str):
    """Parse a ``YYYY-MM-DD`` query filter; refuse rather than swallow it."""
    parsed = parse_date(value)
    if parsed is None:
        raise HTTPException(422, f"{field} must be a valid YYYY-MM-DD date")
    return parsed


# ---------------------------------------------------------------------------
# Routes — filing
# ---------------------------------------------------------------------------

@router.post("/api/v1/schedules/{schedule_id}/requests", status_code=201)
def create_request(schedule_id: str, data: RequestCreate,
                   auth: AuthContext = Depends(
                       require_permission(REQUEST_CAPABILITY))):
    """File a request against one schedule.

    The doctor, the branch and the organization come from the schedule row.  A
    request that duplicates a pending one, or that overlaps hours another pending
    request already covers, is a **409**: two live answers to the same question
    would be decided twice and contradict each other.  Overlap is tested with
    that same interval rule the block module uses, so the workflow cannot refuse
    a combination the enforcement would treat as a harmless union.
    """
    built = validate_request(
        request_type=data.request_type, start_date=data.start_date,
        end_date=data.end_date, start_time=data.start_time,
        end_time=data.end_time, reason=data.reason)
    if not built["ok"]:
        raise _refusal(built["error"])
    values = built["value"]

    session = SessionFactory()
    try:
        schedule = scoped_schedule(session, auth, schedule_id)
        for other in _pending_for_doctor(session, auth.organization_id,
                                         schedule.doctor_id):
            if is_duplicate(values, other):
                raise _refusal("duplicate_request", 409)
            if windows_overlap(values, other):
                raise _refusal("conflict_request", 409)

        row = ScheduleChangeRequest(
            organization_id=auth.organization_id,
            branch_id=schedule.branch_id,
            schedule_id=schedule.id,
            # The schedule's doctor, never a body field.
            doctor_id=schedule.doctor_id,
            request_type=values["request_type"],
            start_date=values["start_date"],
            end_date=values["end_date"],
            start_time=values["start_time"],
            end_time=values["end_time"],
            reason=values["reason"],
            status=PENDING,
            requested_by=auth.user_id,
            impact_snapshot={})
        session.add(row)
        session.flush()
        record_audit(session, service=SERVICE, org_id=auth.organization_id,
                     action="schedule.request_submitted",
                     target_type="schedule_change_request", target_id=row.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     branch_id=schedule.branch_id, after=request_dict(row),
                     reason=values["reason"])
        try:
            session.commit()
        except IntegrityError:
            # The partial unique index caught a duplicate the pre-check raced
            # past (two requests filed at the same instant).  The database is the
            # guarantee; the pre-check only produces the better message.
            session.rollback()
            raise _refusal("duplicate_request", 409)
        return request_dict(row)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.get("/api/v1/schedules/{schedule_id}/requests")
def list_schedule_requests(schedule_id: str,
                           status: Optional[str] = Query(None),
                           auth: AuthContext = Depends(require_permission("schedule.read"))):
    """The requests filed against one schedule.

    Reading needs ``schedule.read`` (WPA-1 F-2.3) plus the schedule's branch and
    doctor scope — the same rule the schedule's block list follows — because a
    doctor must be able to see the answer to their own question, and the front
    desk must be able to see whether a change it is waiting on has been decided.
    """
    if status is not None and status not in STATUSES:
        raise HTTPException(422, f"unknown status: {status}")
    session = SessionFactory()
    try:
        schedule = scoped_schedule(session, auth, schedule_id)
        query = session.query(ScheduleChangeRequest).filter(
            ScheduleChangeRequest.schedule_id == schedule.id,
            ScheduleChangeRequest.organization_id == auth.organization_id)
        if status:
            query = query.filter(ScheduleChangeRequest.status == status)
        rows = query.order_by(ScheduleChangeRequest.start_date,
                              ScheduleChangeRequest.requested_at).all()
        return [request_dict(row) for row in rows]
    finally:
        session.close()


@router.get("/api/v1/schedule-requests")
def list_requests(status: Optional[str] = Query(None),
                  request_type: Optional[str] = Query(None),
                  branch_id: Optional[str] = Query(None),
                  doctor_id: Optional[str] = Query(None),
                  date_from: Optional[str] = Query(None),
                  date_to: Optional[str] = Query(None),
                  auth: AuthContext = Depends(require_permission("schedule.read"))):
    """The review queue: requests this caller may see, pending first.

    ``schedule.read`` is the entrance (WPA-1 F-2.3); *what* the caller sees is
    still decided by scope, in the server's order — organization from the token,
    then doctor scope, then branch scope — and a request-supplied filter can only
    *narrow* it.  A doctor calling this route sees their own requests; a branch
    administrator sees their branch; an organization administrator sees the
    organization.  A branch filter outside the caller's reach is the same
    non-disclosing 404 an unknown id gets.
    """
    if status is not None and status not in STATUSES:
        raise HTTPException(422, f"unknown status: {status}")
    if request_type is not None and request_type not in REQUEST_TYPES:
        raise HTTPException(422, f"unknown request type: {request_type}")
    session = SessionFactory()
    try:
        query = session.query(ScheduleChangeRequest).filter(
            ScheduleChangeRequest.organization_id == auth.organization_id)
        scope = auth.doctor_scope()
        if scope is not None:
            # Three states, exactly as ``AuthContext.doctor_scope`` documents: no
            # confinement, an empty scope that fails closed, or a list that
            # confines the read.
            if not scope:
                raise HTTPException(403, "doctor scope required")
            if doctor_id and doctor_id not in scope:
                raise HTTPException(404, "not found")
            query = query.filter(ScheduleChangeRequest.doctor_id.in_(scope))
        elif doctor_id:
            query = query.filter(ScheduleChangeRequest.doctor_id == doctor_id)
        if branch_id:
            if not branch_accessible(auth, branch_id):
                raise HTTPException(404, "not found")
            query = query.filter(ScheduleChangeRequest.branch_id == branch_id)
        elif not (auth.is_org_admin or auth.is_super_admin
                  or auth.can_cross_org) and auth.branch_id:
            query = query.filter(
                ScheduleChangeRequest.branch_id == auth.branch_id)
        if status:
            query = query.filter(ScheduleChangeRequest.status == status)
        if request_type:
            query = query.filter(
                ScheduleChangeRequest.request_type == request_type)
        if date_from:
            lower = _date_filter(date_from, "date_from")
            query = query.filter(ScheduleChangeRequest.end_date >= lower)
        if date_to:
            upper = _date_filter(date_to, "date_to")
            query = query.filter(ScheduleChangeRequest.start_date <= upper)
        rows = query.order_by(ScheduleChangeRequest.status,
                              ScheduleChangeRequest.start_date,
                              ScheduleChangeRequest.requested_at).all()
        return [request_dict(row) for row in rows]
    finally:
        session.close()


@router.get("/api/v1/schedule-requests/{request_id}/impact")
def request_impact(request_id: str,
                   auth: AuthContext = Depends(require_permission("schedule.read"))):
    """Exactly which appointments an approval would sit on top of.

    Read-only: it writes nothing, changes nothing and decides nothing.  It exists
    so an approval can be *informed* rather than blind, and the count it returns
    is what ``POST …/approve`` asks the reviewer to repeat back.
    """
    session = SessionFactory()
    try:
        row = scoped_request(session, auth, request_id)
        return dict(_impact_payload(session, row), request=request_dict(row))
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Routes — deciding
# ---------------------------------------------------------------------------

def _locked(session, auth: AuthContext,
            request_id: str) -> ScheduleChangeRequest:
    """The request, locked for the transaction that will decide it.

    ``SELECT … FOR UPDATE`` is what makes the impact acknowledgement meaningful:
    without it two reviewers could both read "3 appointments", both approve, and
    the second one's block would land on a window the first had already emptied.
    The lock is taken on the request row, which is the row being decided.
    """
    row = session.query(ScheduleChangeRequest).filter(
        ScheduleChangeRequest.id == request_id,
        ScheduleChangeRequest.organization_id == auth.organization_id
    ).with_for_update().first()
    if row is None or not branch_accessible(auth, row.branch_id):
        raise HTTPException(404, "not found")
    return row


@router.post("/api/v1/schedule-requests/{request_id}/approve")
def approve_request(request_id: str, data: ApprovalIn,
                    auth: AuthContext = Depends(
                        require_permission(REVIEW_CAPABILITY))):
    """Approve a pending request: one block, one audit trail, no patient moved.

    Three things happen inside one transaction and nothing else:

    1. the affected appointments are **recomputed** and compared with the count
       the reviewer says they saw (``acknowledge_impact``); a mismatch is a 409
       and writes nothing;
    2. one ``schedule_blocks`` row is created, so the availability read and the
       booking guard need no change at all;
    3. the request is stamped ``approved`` with the actor, the time, the reason
       and the impact snapshot, and two audit events are written — the block's
       own ``schedule.blocked`` and ``schedule.request_approved``.

    Explicitly **not** done: no appointment is cancelled, transferred or
    rescheduled, and no schedule or session row is edited.  BR §13.7 and §19.6
    leave those to the routes that already own them, with their own reasons and
    their own audit.  A request that already carries a decision is a 409: the
    request's state, not the caller's input, is what refuses it.
    """
    session = SessionFactory()
    try:
        row = _locked(session, auth, request_id)
        decision = validate_decision(action="approve", status=row.status,
                                     reason=data.reason)
        if not decision["ok"]:
            code = ("already_decided" if decision["error"] == "not_pending"
                    else decision["error"])
            raise _refusal(code, 409 if code == "already_decided" else 422)

        affected = affected_appointments(session, row)
        shown = impact_summary([_row_payload(appointment)
                                for appointment in affected])
        if int(data.acknowledge_impact) != shown["count"]:
            raise _refusal(
                "impact_mismatch", 409,
                f"this window now holds {shown['count']} appointment(s) and the "
                f"approval named {int(data.acknowledge_impact)}; re-read the "
                "impact and decide again")

        before = request_dict(row)
        block = ScheduleBlock(
            organization_id=row.organization_id,
            branch_id=row.branch_id,
            schedule_id=row.schedule_id,
            doctor_id=row.doctor_id,
            start_date=row.start_date,
            end_date=row.end_date,
            start_time=row.start_time,
            end_time=row.end_time,
            reason=block_reason(row.request_type, row.reason),
            status=ACTIVE_BLOCK,
            created_by=auth.user_id)
        session.add(block)
        session.flush()

        row.status = APPROVED
        row.decided_by = auth.user_id
        row.decided_at = datetime.now(timezone.utc)
        row.decision_reason = decision["value"]["reason"] or ""
        row.applied_block_id = block.id
        # The snapshot is the *decision's* evidence: what the reviewer was told,
        # what they acknowledged, and whether the block can still change
        # anything.  Ids, not identities (BR §41).
        row.impact_snapshot = dict(
            shown,
            acknowledged=int(data.acknowledge_impact),
            enforcement=enforceable(row.start_date, row.end_date),
            decided_by=auth.user_id)
        session.flush()

        record_audit(session, service=SERVICE, org_id=auth.organization_id,
                     action="schedule.blocked", target_type="schedule_block",
                     target_id=block.id, actor_id=auth.user_id,
                     actor_role=auth.role, branch_id=row.branch_id,
                     after=block_dict(block), reason=block.reason or "")
        record_audit(session, service=SERVICE, org_id=auth.organization_id,
                     action="schedule.request_approved",
                     target_type="schedule_change_request", target_id=row.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     branch_id=row.branch_id, before=before,
                     after=request_dict(row), reason=row.decision_reason or "")
        session.commit()
        return {"request": request_dict(row), "block": block_dict(block)}
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.post("/api/v1/schedule-requests/{request_id}/reject")
def reject_request(request_id: str, data: DecisionIn,
                   auth: AuthContext = Depends(
                       require_permission(REVIEW_CAPABILITY))):
    """Reject a pending request, with a reason that is kept.

    A rejection changes no availability: the doctor stays exactly as available as
    they were.  The reason is mandatory because "no" without a stated cause is
    not a decision anybody can review later (BR §40).
    """
    session = SessionFactory()
    try:
        row = _locked(session, auth, request_id)
        decision = validate_decision(action="reject", status=row.status,
                                     reason=data.reason, require_reason=True)
        if not decision["ok"]:
            code = ("already_decided" if decision["error"] == "not_pending"
                    else decision["error"])
            raise _refusal(code, 409 if code == "already_decided" else 422)
        before = request_dict(row)
        row.status = REJECTED
        row.decided_by = auth.user_id
        row.decided_at = datetime.now(timezone.utc)
        row.decision_reason = decision["value"]["reason"]
        session.flush()
        record_audit(session, service=SERVICE, org_id=auth.organization_id,
                     action="schedule.request_rejected",
                     target_type="schedule_change_request", target_id=row.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     branch_id=row.branch_id, before=before,
                     after=request_dict(row), reason=row.decision_reason or "")
        session.commit()
        return request_dict(row)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.post("/api/v1/schedule-requests/{request_id}/withdraw")
def withdraw_request(request_id: str, data: DecisionIn,
                     auth: AuthContext = Depends(
                         require_permission(REQUEST_CAPABILITY))):
    """Withdraw your own pending request.

    Only the person who filed it may withdraw it — a reviewer's answer to a
    request is a rejection, which carries their name and their reason in the
    trail.  A withdrawal by anyone else is a 403: it is about the caller's own
    authority, not about hiding another tenant's identifier, so there is nothing
    to mask.
    """
    session = SessionFactory()
    try:
        row = _locked(session, auth, request_id)
        if row.requested_by != auth.user_id:
            raise _refusal("requester_only", 403)
        decision = validate_decision(action="withdraw", status=row.status,
                                     reason=data.reason)
        if not decision["ok"]:
            code = ("already_decided" if decision["error"] == "not_pending"
                    else decision["error"])
            raise _refusal(code, 409 if code == "already_decided" else 422)
        before = request_dict(row)
        row.status = WITHDRAWN
        row.decided_by = auth.user_id
        row.decided_at = datetime.now(timezone.utc)
        row.decision_reason = decision["value"]["reason"] or ""
        session.flush()
        record_audit(session, service=SERVICE, org_id=auth.organization_id,
                     action="schedule.request_withdrawn",
                     target_type="schedule_change_request", target_id=row.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     branch_id=row.branch_id, before=before,
                     after=request_dict(row), reason=row.decision_reason or "")
        session.commit()
        return request_dict(row)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
