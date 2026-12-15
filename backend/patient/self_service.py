"""VS-08 — the patient plane's own routes (login refusal + own-record reads).

POB-27 requires an SMS OTP for patient login and no provider is configured, so
this module **cannot complete a login** and never mints a token.  What it does
implement truthfully:

* ``POST /api/v1/self/login`` — checks the account exists, the password matches
  and the activation predicate holds.  With the organisation setting off it
  refuses ``403 SELF_SERVICE_DISABLED`` and writes a domain denial audit row
  (about the caller's own account; no existence oracle).  With it on, login
  stops at ``503 CHANNEL_NOT_CONFIGURED`` because the SMS channel is absent —
  nothing is minted and nothing is substituted.
* ``GET /api/v1/self/me`` and ``GET /api/v1/self/patients/{patient_id}`` — the
  patient's own profile only; another patient's id is a non-disclosing 404,
  recorded by the service-wide denial middleware.
* ``GET /api/v1/self/appointments/{appointment_id}`` — the patient's own
  appointment only; another patient's appointment is 404.
"""

import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from common.audit import record_audit
from common.database import SessionFactory
from common.denial_audit import DOMAIN_DENIAL_HEADER
from common.models import Appointment, Organization, Patient, PatientAccount
from common.patient_auth import PatientAuthContext, require_patient
from common.phone import InvalidMobileNumber, normalize_bd_mobile

router = APIRouter(tags=["self-service"])


class PatientLoginRequest(BaseModel):
    organization_id: str
    mobile: str
    password: str


def _profile(patient: Patient) -> dict:
    """The patient's own profile — operational fields only, no clinical data."""
    return {
        "id": patient.id,
        "organization_id": patient.organization_id,
        "name": patient.name,
        "mobile": patient.mobile,
        "date_of_birth": patient.date_of_birth or "",
        "age": patient.age,
        "sex": patient.sex or "",
        "address": patient.address or "",
        "status": patient.status or "active",
    }


def _appointment_view(row: Appointment) -> dict:
    return {
        "id": row.id,
        "organization_id": row.organization_id,
        "branch_id": row.branch_id,
        "doctor_id": row.doctor_id,
        "appointment_date": str(row.appointment_date) if row.appointment_date else "",
        "start_time": row.start_time or "",
        "serial_number": row.serial_number,
        "appointment_type": row.appointment_type,
        "status": row.status,
    }
@router.post("/api/v1/self/login")
def patient_login(data: PatientLoginRequest):
    """Fail-closed patient login.  No token is ever minted here today."""
    session = SessionFactory()
    try:
        org = session.query(Organization).filter(
            Organization.id == data.organization_id).first()
        try:
            mobile = normalize_bd_mobile(data.mobile)
        except InvalidMobileNumber:
            raise HTTPException(401, "invalid credentials")
        account = None
        if org is not None:
            account = session.query(PatientAccount).filter(
                PatientAccount.organization_id == org.id,
                PatientAccount.identifier_kind == "mobile",
                PatientAccount.identifier_normalised == mobile,
            ).first()
        # Every failure before the organisation switch is one generic refusal:
        # login is never an oracle for whether a number is registered here.
        if account is None:
            raise HTTPException(401, "invalid credentials")
        if not bcrypt.checkpw(
                (data.password or "").encode(),
                account.password_hash.encode()):
            raise HTTPException(401, "invalid credentials")
        if (account.status != "active"
                or account.contact_verified_at is None
                or account.patient_id is None
                or account.patient_link_confirmed_at is None):
            raise HTTPException(401, "invalid credentials")
        if not org.patient_self_service_enabled:
            record_audit(
                session, service="patient", org_id=org.id,
                action="patient.login.denied", target_type="patient_account",
                target_id=account.id, actor_id=account.id,
                actor_role="patient",
                after={"reason": "self_service_disabled"},
                reason="patient self-service disabled for organization",
            )
            session.commit()
            raise HTTPException(
                403, "SELF_SERVICE_DISABLED",
                headers={DOMAIN_DENIAL_HEADER: "1"})
        # POB-27: login requires a delivered-and-consumed SMS OTP.  The SMS
        # provider module is not implemented/configured (VS-12, GATE-MSG), so
        # the operation does not complete and nothing is substituted.
        record_audit(
            session, service="patient", org_id=org.id,
            action="patient.login.channel_unavailable",
            target_type="patient_account", target_id=account.id,
            actor_id=account.id, actor_role="patient",
            after={"reason": "sms_channel_not_configured"},
            reason="SMS OTP channel unavailable",
        )
        session.commit()
        raise HTTPException(503, "CHANNEL_NOT_CONFIGURED")
    except HTTPException:
        session.rollback()
        raise
    finally:
        session.close()
@router.get("/api/v1/self/me")
def get_my_profile(auth: PatientAuthContext = Depends(require_patient)):
    session = SessionFactory()
    try:
        patient = session.query(Patient).filter(
            Patient.id == auth.patient_id,
            Patient.organization_id == auth.organization_id,
        ).first()
        if patient is None:
            raise HTTPException(404, "not found")
        return _profile(patient)
    finally:
        session.close()


@router.get("/api/v1/self/patients/{patient_id}")
def get_own_patient_profile(
        patient_id: str,
        auth: PatientAuthContext = Depends(require_patient)):
    if patient_id != auth.patient_id:
        raise HTTPException(404, "not found")
    session = SessionFactory()
    try:
        patient = session.query(Patient).filter(
            Patient.id == auth.patient_id,
            Patient.organization_id == auth.organization_id,
        ).first()
        if patient is None:
            raise HTTPException(404, "not found")
        return _profile(patient)
    finally:
        session.close()


@router.get("/api/v1/self/appointments/{appointment_id}")
def get_own_appointment(
        appointment_id: str,
        auth: PatientAuthContext = Depends(require_patient)):
    session = SessionFactory()
    try:
        row = session.query(Appointment).filter(
            Appointment.id == appointment_id,
            Appointment.organization_id == auth.organization_id,
            Appointment.patient_id == auth.patient_id,
        ).first()
        if row is None:
            raise HTTPException(404, "not found")
        return _appointment_view(row)
    finally:
        session.close()


