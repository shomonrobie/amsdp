"""VS-09 — patient self-service discovery, availability, booking and cancellation.

This router lives on the appointment service because a patient booking must use
the **same** write path, doctor lock, hold expiry and database seat claim as a
staff booking (``appointment.main.create_appointment``).  It reaches that path
through a narrow patient-scoped auth adapter: every query remains confined to
the organisation in the verified patient token, the patient id is derived from
the token (never accepted from a body), and the adapter holds no staff
capability.  Discovery and availability are read-only and use the shared
authoritative slot calculation in ``common.availability``.

All routes require an active, contact-verified, linked patient in an
organisation whose self-service flag is on — ``common.patient_auth.require_patient``
re-checks that predicate on every request.  Errors are non-disclosing and no
response contains another patient's data or any clinical information.
"""

import time
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import or_

from common.availability import schedule_availability
from common.branch_scope import is_operating_status
from common.config import get_cancellation_config
from common.database import SessionFactory
from common.locations import location_label
from common.models import (Appointment, Branch, Doctor, DoctorBranch,
                           Organization, Schedule, ScheduleSession)
from common.patient_auth import PatientAuthContext, require_patient
from common.slots import HHMM_PATTERN
from common.timeutil import operational_now

try:
    from .cancellation import evaluate as cancellation_state, \
        late_message as cancellation_late_message
except ImportError:  # pragma: no cover — top-level module execution
    from cancellation import (evaluate as cancellation_state,  # type: ignore
                              late_message as cancellation_late_message)

router = APIRouter(prefix="/api/v1/self", tags=["self-service"])

#: Per-principal sliding-window limits.  In-process, like the other lightweight
#: public-route limiters in this tree; a durable cross-process limiter remains
#: the hardening item recorded in VS-15.
DISCOVERY_LIMIT = 60
BOOKING_LIMIT = 20
RATE_WINDOW_SECONDS = 60.0
_RATE: dict[str, list[float]] = {}


def reset_rate_limits() -> None:
    """Clear the in-process rate-limit state (tests and process restart)."""
    _RATE.clear()


def _check_rate(bucket: str, account_id: str) -> None:
    now = time.time()
    limit = BOOKING_LIMIT if bucket == "booking" else DISCOVERY_LIMIT
    key = f"{bucket}:{account_id}"
    stamps = [t for t in _RATE.get(key, []) if now - t < RATE_WINDOW_SECONDS]
    if len(stamps) >= limit:
        retry = int(RATE_WINDOW_SECONDS - (now - stamps[0])) + 1
        raise HTTPException(
            429, "rate_limited",
            headers={"Retry-After": str(max(1, retry)),
                     "X-RateLimit-Remaining": "0",
                     "X-RateLimit-Reset": str(int(now + RATE_WINDOW_SECONDS))})
    stamps.append(now)
    _RATE[key] = stamps


def _throttled(bucket: str):
    def dependency(auth: PatientAuthContext = Depends(require_patient)):
        _check_rate(bucket, auth.account_id)
        return auth
    return dependency


def _appointment_main():
    """Late import of the appointment module: it includes this router."""
    try:
        from . import main as appointment_main
    except ImportError:  # pragma: no cover — top-level module execution
        import main as appointment_main  # type: ignore
    return appointment_main


class _PatientBookingAuth:
    """Narrow auth adapter for reusing ``create_appointment``.

    It is **not** a staff principal and holds no capability.  Its
    ``is_org_admin`` property is True only so the existing branch-resolution
    helper treats every branch of the token's own organisation as reachable;
    every model query in the booking path is filtered by
    ``self.organization_id`` derived from the verified patient token.
    """

    def __init__(self, patient_auth: PatientAuthContext):
        self.patient_id = patient_auth.patient_id
        self.account_id = patient_auth.account_id
        self.user_id = patient_auth.account_id
        self.organization_id = patient_auth.organization_id
        self.branch_id = None
        self.role = "patient"
        self.username = ""
        self.locale = "en"
        self.status = "active"
        self.token_payload = patient_auth.token_payload
        self.doctor_id = None
        self.assigned_doctor_ids = []
        self.capability_grants = []
        self.floor_id = None
        self.reception_enabled = True

    @property
    def is_org_admin(self) -> bool:
        return True

    @property
    def is_super_admin(self) -> bool:
        return False

    @property
    def can_cross_org(self) -> bool:
        return False

    @property
    def is_organization_wide(self) -> bool:
        return True

    def has_capability(self, capability: str, branch_id: Optional[str] = None) -> bool:
        return False

    def doctor_scope(self):
        return None

    def can_access_doctor(self, doctor_id) -> bool:
        return True

    def may_read_doctor(self, doctor_id) -> bool:
        return True


class PatientBookingRequest(BaseModel):
    doctor_id: str
    branch_id: str
    appointment_date: str
    start_time: str = Field(pattern=HHMM_PATTERN)
    notes: str = ""


class PatientCancelRequest(BaseModel):
    reason: str = ""


def _patient_appointment_view(appt: Appointment) -> dict:
    """Own-appointment payload — operational fields only, no clinical data."""
    return {
        "id": appt.id,
        "organization_id": appt.organization_id,
        "branch_id": appt.branch_id or "",
        "doctor_id": appt.doctor_id,
        "appointment_date": str(appt.appointment_date) if appt.appointment_date else "",
        "start_time": appt.start_time or "",
        "serial_number": appt.serial_number,
        "appointment_type": appt.appointment_type or "scheduled",
        "booking_source": appt.booking_source or "online",
        "status": appt.status or "BOOKED",
        "token_number": appt.token_number or "",
        "hold_expires_at": (str(appt.hold_expires_at)
                            if getattr(appt, "hold_expires_at", None) else ""),
        "floor_id": appt.floor_id or "",
        "floor_name": appt.floor_name or "",
        "department_id": appt.department_id or "",
        "department_name": appt.department_name or "",
        "room_id": appt.room_id or "",
        "room_name": appt.room_name or "",
        "location_label": location_label(appt),
        "cancellable": (appt.status or "BOOKED") in (
            "BOOKED", "AWAITING_CONFIRMATION", "CONFIRMED", "CHECKED_IN",
            "IN_QUEUE"),
    }


def _doctor_view(session, doctor: Doctor) -> dict:
    """A published doctor profile with the locations configured for them."""
    assignments = session.query(DoctorBranch).filter(
        DoctorBranch.doctor_id == doctor.id,
        DoctorBranch.status == "active").all()
    branches = []
    locations = []
    seen_locations = set()
    for assignment in assignments:
        branch = assignment.branch
        if branch is None or not is_operating_status(branch.status):
            continue
        branches.append({
            "id": branch.id,
            "name": branch.name,
            "code": branch.code or "",
            "is_primary": bool(assignment.is_primary),
            "consultation_fee": (assignment.consultation_fee_override
                                 if assignment.consultation_fee_override is not None
                                 else doctor.consultation_fee),
        })
        sessions = session.query(ScheduleSession).filter(
            ScheduleSession.organization_id == doctor.organization_id,
            ScheduleSession.branch_id == branch.id,
            ScheduleSession.doctor_id == doctor.id,
            ScheduleSession.status == "active").all()
        for row in sessions:
            location = {
                "branch_id": branch.id,
                "branch_name": branch.name,
                "floor_id": row.floor_id or "",
                "floor_name": row.floor.name if row.floor else "",
                "department_id": row.department_id or "",
                "department_name": row.department.name if row.department else "",
                "room_id": row.room_id or "",
                "room_name": row.room.name if row.room else "",
            }
            key = tuple(sorted(location.items()))
            if key not in seen_locations:
                seen_locations.add(key)
                locations.append(location)
    return {
        "id": doctor.id,
        "name": doctor.name,
        "speciality": doctor.speciality or "",
        "qualification": doctor.qualification or "",
        "consultation_fee": doctor.consultation_fee,
        "branches": branches,
        "locations": locations,
    }


@router.get("/doctors")
def list_published_doctors(
        q: str = Query(""),
        branch_id: Optional[str] = Query(None),
        auth: PatientAuthContext = Depends(_throttled("discovery"))):
    session = SessionFactory()
    try:
        query = session.query(Doctor).filter(
            Doctor.organization_id == auth.organization_id,
            Doctor.status == "active")
        term = (q or "").strip()
        if term:
            like = f"%{term}%"
            query = query.filter(or_(
                Doctor.name.ilike(like),
                Doctor.speciality.ilike(like),
                Doctor.qualification.ilike(like)))
        if branch_id:
            branch = session.query(Branch).filter(
                Branch.id == branch_id,
                Branch.organization_id == auth.organization_id).first()
            if branch is None or not is_operating_status(branch.status):
                raise HTTPException(404, "not found")
            query = query.join(
                DoctorBranch, DoctorBranch.doctor_id == Doctor.id).filter(
                DoctorBranch.branch_id == branch_id,
                DoctorBranch.status == "active")
        doctors = query.order_by(Doctor.name).all()
        items = [_doctor_view(session, doctor) for doctor in doctors]
        if branch_id:
            items = [item for item in items
                     if any(b["id"] == branch_id for b in item["branches"])]
        return {"items": items, "total": len(items)}
    finally:
        session.close()


def _doctor_for_org(session, auth, doctor_id: str) -> Doctor:
    doctor = session.query(Doctor).filter(
        Doctor.id == doctor_id,
        Doctor.organization_id == auth.organization_id,
        Doctor.status == "active").first()
    if doctor is None:
        raise HTTPException(404, "not found")
    return doctor


@router.get("/doctors/{doctor_id}/availability")
def get_patient_doctor_availability(
        doctor_id: str,
        date_str: str = Query(..., alias="date"),
        branch_id: Optional[str] = Query(None),
        auth: PatientAuthContext = Depends(_throttled("discovery"))):
    try:
        target = date.fromisoformat(date_str)
    except ValueError:
        raise HTTPException(422, "invalid date, use YYYY-MM-DD")
    session = SessionFactory()
    try:
        doctor = _doctor_for_org(session, auth, doctor_id)
        if branch_id:
            branch = session.query(Branch).filter(
                Branch.id == branch_id,
                Branch.organization_id == auth.organization_id).first()
            if branch is None or not is_operating_status(branch.status):
                raise HTTPException(404, "not found")
        org = session.query(Organization).filter(
            Organization.id == auth.organization_id).first()
        schedules = session.query(Schedule).filter(
            Schedule.organization_id == auth.organization_id,
            Schedule.doctor_id == doctor.id).all()
        branches = {}
        for schedule in schedules:
            if branch_id and schedule.branch_id != branch_id:
                continue
            if (schedule.status or "active").lower() != "active":
                continue
            branch = session.query(Branch).filter(
                Branch.id == schedule.branch_id,
                Branch.organization_id == auth.organization_id).first()
            if branch is None or not is_operating_status(branch.status):
                continue
            payload = schedule_availability(
                session, schedule=schedule, target=target, organization=org)
            free = [{"start_time": slot["start_time"],
                     "end_time": slot["end_time"],
                     "available": slot["available"]}
                    for slot in payload["slots"]
                    if slot["available"] > 0 and not slot["blocked"]]
            if not free:
                continue
            key = branch.id
            if key not in branches:
                branches[key] = {
                    "branch_id": branch.id,
                    "branch_name": branch.name,
                    "branch_code": branch.code or "",
                    "slots": [],
                }
            existing = {(s["start_time"], s["end_time"])
                        for s in branches[key]["slots"]}
            for slot in free:
                pair = (slot["start_time"], slot["end_time"])
                if pair not in existing:
                    existing.add(pair)
                    branches[key]["slots"].append(slot)
        result = sorted(branches.values(), key=lambda b: b["branch_name"])
        return {"doctor_id": doctor.id, "date": target.isoformat(),
                "branches": result}
    finally:
        session.close()


@router.get("/appointments")
def list_own_appointments(
        auth: PatientAuthContext = Depends(_throttled("discovery"))):
    session = SessionFactory()
    try:
        rows = session.query(Appointment).filter(
            Appointment.organization_id == auth.organization_id,
            Appointment.patient_id == auth.patient_id).order_by(
            Appointment.appointment_date.desc(),
            Appointment.start_time.asc(),
            Appointment.id.asc()).all()
        items = [_patient_appointment_view(row) for row in rows]
        return {"items": items, "total": len(items)}
    finally:
        session.close()


@router.get("/appointments/{appointment_id}")
def get_own_appointment(
        appointment_id: str,
        auth: PatientAuthContext = Depends(_throttled("discovery"))):
    session = SessionFactory()
    try:
        row = session.query(Appointment).filter(
            Appointment.id == appointment_id,
            Appointment.organization_id == auth.organization_id,
            Appointment.patient_id == auth.patient_id).first()
        if row is None:
            raise HTTPException(404, "not found")
        return _patient_appointment_view(row)
    finally:
        session.close()


@router.post("/appointments", status_code=201)
def book_own_appointment(
        data: PatientBookingRequest,
        auth: PatientAuthContext = Depends(_throttled("booking"))):
    """Book one of this doctor's published slots for the authenticated patient.

    Calls the existing appointment write path so the doctor row lock, lapsed
    hold expiry, blocked-period guard, capacity arithmetic and database seat
    claim are exactly those a receptionist booking obeys.  The patient id is
    the token's linked patient; the body cannot name another patient.
    """
    main_mod = _appointment_main()
    bridge = _PatientBookingAuth(auth)
    request = main_mod.AppointmentCreate(
        patient_id=auth.patient_id,
        doctor_id=data.doctor_id,
        branch_id=data.branch_id,
        appointment_date=data.appointment_date,
        start_time=data.start_time,
        appointment_type="scheduled",
        booking_source="online",
        notes=(data.notes or "").strip(),
    )
    result = main_mod.create_appointment(request, auth=bridge)
    return _patient_appointment_view_from_dict(result)


def _patient_appointment_view_from_dict(payload: dict) -> dict:
    """Map the canonical appointment payload onto the patient-safe subset."""
    status = payload.get("status", "BOOKED")
    return {
        "id": payload.get("id", ""),
        "organization_id": payload.get("organization_id", ""),
        "branch_id": payload.get("branch_id") or "",
        "doctor_id": payload.get("doctor_id", ""),
        "appointment_date": payload.get("appointment_date", ""),
        "start_time": payload.get("start_time", ""),
        "serial_number": payload.get("serial_number"),
        "appointment_type": payload.get("appointment_type", "scheduled"),
        "booking_source": payload.get("booking_source", "online"),
        "status": status,
        "token_number": payload.get("token_number", ""),
        "hold_expires_at": payload.get("hold_expires_at", ""),
        "floor_id": payload.get("floor_id") or "",
        "floor_name": payload.get("floor_name") or "",
        "department_id": payload.get("department_id") or "",
        "department_name": payload.get("department_name") or "",
        "room_id": payload.get("room_id") or "",
        "room_name": payload.get("room_name") or "",
        "location_label": payload.get("location_label", ""),
        "cancellable": status in (
            "BOOKED", "AWAITING_CONFIRMATION", "CONFIRMED", "CHECKED_IN",
            "IN_QUEUE"),
    }


@router.post("/appointments/{appointment_id}/cancel")
def cancel_own_appointment(
        appointment_id: str,
        data: PatientCancelRequest,
        auth: PatientAuthContext = Depends(_throttled("booking"))):
    """Cancel the authenticated patient's own booking under the approved rule.

    The facility's configured cancellation deadline applies (BR §19).  A
    patient holds no ``appointment.cancel_late`` capability, so a cancellation
    inside a configured deadline is refused with the same rule's message; an
    authorised staff member must handle the exception.  Repeating the call for
    an already cancelled appointment returns the current record without a
    second release or a second audit row.
    """
    session = SessionFactory()
    try:
        appt = session.query(Appointment).filter(
            Appointment.id == appointment_id,
            Appointment.organization_id == auth.organization_id,
            Appointment.patient_id == auth.patient_id,
        ).with_for_update().first()
        if appt is None:
            raise HTTPException(404, "not found")
        if (appt.status or "") == "CANCELLED":
            return _patient_appointment_view(appt)
        reason = (data.reason or "").strip()
        if not reason:
            raise HTTPException(422, "cancellation reason is required")
        org = session.query(Organization).filter(
            Organization.id == auth.organization_id).first()
        policy = get_cancellation_config(org.config if org else None)
        now = operational_now(session, auth.organization_id)
        state = cancellation_state(
            appointment_date=appt.appointment_date,
            start_time=appt.start_time, now=now,
            cutoff_minutes=policy["cutoff_minutes"])
        if state["late"]:
            raise HTTPException(403, cancellation_late_message(
                cutoff_minutes=state["cutoff_minutes"],
                minutes_to_start=state["minutes_to_start"]))
        main_mod = _appointment_main()
        bridge = _PatientBookingAuth(auth)
        main_mod._apply_status_transition(
            session, appt, new_status="CANCELLED", auth=bridge, reason=reason,
            detail={
                "self_service": True,
                "cancellation_cutoff_minutes": state["cutoff_minutes"],
                "minutes_to_start": state["minutes_to_start"],
                "late_cancellation": False,
            })
        session.commit()
        return _patient_appointment_view(appt)
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()



