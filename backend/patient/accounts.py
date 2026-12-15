"""VS-08 — patient accounts, the organisation setting and staff link confirmation.

Architecture V1.3.3 §I.7.2–§I.7.6.  Surfaces:

* ``GET/PUT /api/v1/orgs/{org_id}/patient-accounts-config`` — the organisation
  switch ``organizations.patient_self_service_enabled`` (default off).  Only
  ``org.manage`` may change it; enabling requires at least one branch and a
  working SMS channel.  With today's absent SMS provider module the enable
  request is refused truthfully (409) and audited.  Disabling rewrites no
  ``patient_accounts`` row.
* ``POST /api/v1/patient-accounts/{account_id}/link`` — staff confirmation of a
  pending patient link (``patient.update``, foreign = 404).
* ``find_or_create_pending_account`` — deterministic duplicate handling: the
  same organisation + canonical mobile resolves to the same account row.
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError

from common.audit import record_audit
from common.auth import AuthContext, require_permission
from common.database import SessionFactory
from common.models import Branch, Organization, Patient, PatientAccount
from common.phone import InvalidMobileNumber, normalize_bd_mobile
from common.sms import sms_channel_configured

router = APIRouter(tags=["patient-accounts"])

ENABLE_REFUSED = "organization.patient_self_service.enable_refused"
RESOLUTIONS = {"ambiguous_confirmed", "no_match_new_record",
               "no_match_existing_record"}


class PatientAccountsConfigUpdate(BaseModel):
    enabled: Optional[bool] = None


class PatientLinkRequest(BaseModel):
    patient_id: str
    resolution: str = "no_match_existing_record"


def _scoped_org(auth: AuthContext, org_id: str) -> str:
    """Non-disclosing tenant gate: a foreign organization is 404, not 403."""
    if auth.is_super_admin or auth.organization_id == org_id:
        return org_id
    raise HTTPException(404, "organization not found")


def _org_or_404(session, org_id: str) -> Organization:
    org = session.query(Organization).filter(Organization.id == org_id).first()
    if org is None:
        raise HTTPException(404, "organization not found")
    return org


def _view(org: Organization) -> dict:
    return {
        "organization_id": org.id,
        "patient_self_service": {
            "enabled": bool(org.patient_self_service_enabled),
        },
    }


def mask_mobile(value: str) -> str:
    """Number mask used in any staff view — never the full canonical value."""
    digits = str(value or "")
    if len(digits) < 5:
        return "****"
    return digits[:3] + "****" + digits[-4:]


def normalise_identifier(mobile: str) -> str:
    try:
        return normalize_bd_mobile(mobile)
    except InvalidMobileNumber:
        raise HTTPException(422, "a valid Bangladeshi mobile number is required")


def find_or_create_pending_account(session, *, organization_id: str,
                                   mobile: str, password: str):
    """Resolve duplicate registration deterministically.

    One account per ``(organization_id, identifier_kind, identifier_normalised)``
    (the database's unique constraint).  A second call for the same canonical
    mobile returns the existing row with ``created=False`` — it never creates a
    second silent identity.  Callers own commit/rollback.
    """
    normalised = normalize_bd_mobile(mobile)
    existing = session.query(PatientAccount).filter(
        PatientAccount.organization_id == organization_id,
        PatientAccount.identifier_kind == "mobile",
        PatientAccount.identifier_normalised == normalised,
    ).first()
    if existing is not None:
        return existing, False
    account = PatientAccount(
        id=str(uuid.uuid4()),
        organization_id=organization_id,
        identifier_kind="mobile",
        identifier_normalised=normalised,
        password_hash=bcrypt.hashpw(
            (password or "").encode(), bcrypt.gensalt()).decode(),
        status="pending_verification",
        token_version=1,
    )
    session.add(account)
    session.flush()
    return account, True
@router.get("/api/v1/orgs/{org_id}/patient-accounts-config")
def get_patient_accounts_config(
        org_id: str,
        auth: AuthContext = Depends(require_permission("facility.read"))):
    _scoped_org(auth, org_id)
    session = SessionFactory()
    try:
        return _view(_org_or_404(session, org_id))
    finally:
        session.close()


@router.put("/api/v1/orgs/{org_id}/patient-accounts-config")
def update_patient_accounts_config(
        org_id: str, data: PatientAccountsConfigUpdate,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    _scoped_org(auth, org_id)
    if data.enabled is None:
        raise HTTPException(422, "no changes supplied")
    wanted = bool(data.enabled)
    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        currently = bool(org.patient_self_service_enabled)
        if currently == wanted:
            return _view(org)
        if wanted:
            has_branch = session.query(Branch.id).filter(
                Branch.organization_id == org_id).first() is not None
            if not has_branch:
                record_audit(session, service="organization", org_id=org_id,
                             action=ENABLE_REFUSED, target_type="organization",
                             target_id=org_id, actor_id=auth.user_id,
                             actor_role=auth.role,
                             after={"enabled": False, "reason": "branch_required"})
                session.commit()
                raise HTTPException(409, "at least one branch is required")
            if not sms_channel_configured():
                record_audit(session, service="organization", org_id=org_id,
                             action=ENABLE_REFUSED, target_type="organization",
                             target_id=org_id, actor_id=auth.user_id,
                             actor_role=auth.role,
                             after={"enabled": False,
                                    "reason": "sms_channel_not_configured"})
                session.commit()
                raise HTTPException(
                    409, "SMS channel is not configured; patient self-service "
                         "cannot be enabled")
        org.patient_self_service_enabled = wanted
        record_audit(
            session, service="organization", org_id=org_id,
            action=("organization.patient_self_service.enabled" if wanted
                    else "organization.patient_self_service.disabled"),
            target_type="organization", target_id=org_id,
            actor_id=auth.user_id, actor_role=auth.role,
            before={"enabled": currently}, after={"enabled": wanted},
            reason="patient account setting",
        )
        session.commit()
        return _view(org)
    except HTTPException:
        session.rollback()
        raise
    finally:
        session.close()
@router.post("/api/v1/patient-accounts/{account_id}/link")
def confirm_patient_link(
        account_id: str, data: PatientLinkRequest,
        auth: AuthContext = Depends(require_permission("patient.update"))):
    """Staff confirmation: link a verified pending account to one patient."""
    if data.resolution not in RESOLUTIONS:
        raise HTTPException(422, "invalid resolution")
    if not (data.patient_id or "").strip():
        raise HTTPException(422, "patient_id is required")
    session = SessionFactory()
    try:
        account = session.query(PatientAccount).filter(
            PatientAccount.id == account_id,
            PatientAccount.organization_id == auth.organization_id,
        ).first()
        if account is None:
            raise HTTPException(404, "not found")
        if (account.status != "pending_patient_link"
                or account.contact_verified_at is None):
            raise HTTPException(409, "LINK_NOT_PENDING")
        patient = session.query(Patient).filter(
            Patient.id == data.patient_id.strip(),
            Patient.organization_id == auth.organization_id,
        ).first()
        if patient is None:
            raise HTTPException(404, "not found")
        if session.query(PatientAccount.id).filter(
                PatientAccount.organization_id == auth.organization_id,
                PatientAccount.patient_id == patient.id,
                PatientAccount.id != account.id).first() is not None:
            raise HTTPException(409, "PATIENT_ALREADY_HAS_ACCOUNT")
        now = datetime.now(timezone.utc)
        account.patient_id = patient.id
        account.patient_link_confirmed_at = now
        account.patient_link_source = "staff_confirmed"
        account.status = "active"
        account.last_link_attempt_at = now
        record_audit(
            session, service="patient", org_id=auth.organization_id,
            action="patient_account.link_confirmed",
            target_type="patient_account", target_id=account.id,
            actor_id=auth.user_id, actor_role=auth.role,
            branch_id=auth.branch_id or "",
            after={"patient_id": patient.id,
                   "resolution_kind": data.resolution,
                   "patient_link_source": "staff_confirmed",
                   "status": "active"},
            reason="staff confirmed patient link",
        )
        session.commit()
        return {
            "account_id": account.id,
            "organization_id": account.organization_id,
            "patient_id": account.patient_id,
            "status": account.status,
            "patient_link_source": account.patient_link_source,
            "identifier_masked": mask_mobile(account.identifier_normalised),
        }
    except HTTPException:
        session.rollback()
        raise
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, "PATIENT_ALREADY_HAS_ACCOUNT")
    finally:
        session.close()


