"""VS-12 — the patient plane's verification routes (provider-independent).

Three surfaces, and nothing provider-specific in any of them:

``GET /api/v1/verification/channel``
    Public, non-disclosing channel status: which channel configuration names,
    whether it is configured, and why not when it is not — so a screen can say
    "no message will be sent" plainly instead of pretending one was.

``POST /api/v1/self/verification/challenges``
    Issue a challenge to the account's own identifier.  The credential step is
    the one the login route already uses: an unknown mobile and a wrong password
    answer the same ``401 invalid credentials``, so this route is never an oracle
    for whether a number is registered.  With no channel configured the answer is
    ``503 CHANNEL_NOT_CONFIGURED`` and **nothing becomes verified**.

``POST /api/v1/self/verification/challenges/confirm``
    Exchange a code for ``contact_verified_at`` on the account.  Single use,
    TTL bounded, constant-time compare, every refusal audited.  Completion moves
    ``pending_verification`` → ``pending_patient_link`` and nothing further:
    linkage to a patient record remains the staff-confirmed step of VS-08.

The channel is chosen by configuration and never by the request (Architecture
§I.3); no route here names a provider.
"""

from datetime import datetime, timezone

import bcrypt
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from common.database import SessionFactory
from common.models import Organization, PatientAccount
from common.phone import InvalidMobileNumber, normalize_bd_mobile
from common.verification import (OWNER_PATIENT, PURPOSE_REGISTRATION,
                                 STATE_VERIFIED, channel_status,
                                 confirm_challenge, issue_challenge)

router = APIRouter(tags=["verification"])

#: Detail strings for each outcome reason.  Uniform and non-disclosing.
DETAILS = {
    "channel_not_configured": "CHANNEL_NOT_CONFIGURED",
    "channel_not_applicable": "CHANNEL_NOT_APPLICABLE",
    "delivery_failed": "DELIVERY_FAILED",
    "rate_limited": "RATE_LIMITED",
    "invalid_code": "INVALID_CODE",
    "challenge_already_consumed": "CHALLENGE_ALREADY_CONSUMED",
    "challenge_expired": "CHALLENGE_EXPIRED",
    "challenge_attempts_exceeded": "CHALLENGE_ATTEMPTS_EXCEEDED",
    "contact_changed": "CONTACT_CHANGED",
    "invalid_destination": "INVALID_DESTINATION",
}


class ChallengeStart(BaseModel):
    organization_id: str
    mobile: str
    password: str


class ChallengeConfirm(BaseModel):
    organization_id: str
    mobile: str
    code: str


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _account_for(session, organization_id: str, mobile: str):
    """The account for one (organisation, canonical mobile), or ``(None, None)``."""
    try:
        normalised = normalize_bd_mobile(mobile)
    except InvalidMobileNumber:
        return None, None
    organisation = session.query(Organization).filter(
        Organization.id == organization_id).first()
    if organisation is None:
        return None, None
    account = session.query(PatientAccount).filter(
        PatientAccount.organization_id == organisation.id,
        PatientAccount.identifier_kind == "mobile",
        PatientAccount.identifier_normalised == normalised,
    ).first()
    return organisation, account


@router.get("/api/v1/verification/channel")
def verification_channel_status():
    """What the platform can deliver — and what it cannot, said plainly."""
    return channel_status()


@router.post("/api/v1/self/verification/challenges")
def start_verification(data: ChallengeStart):
    session = SessionFactory()
    try:
        organisation, account = _account_for(session, data.organization_id,
                                             data.mobile)
        if organisation is None or account is None:
            raise HTTPException(401, "invalid credentials")
        if not bcrypt.checkpw((data.password or "").encode(),
                              account.password_hash.encode()):
            raise HTTPException(401, "invalid credentials")
        if account.contact_verified_at is not None:
            raise HTTPException(409, "ALREADY_VERIFIED")

        outcome = issue_challenge(
            session, owner_kind=OWNER_PATIENT, owner_id=account.id,
            organization_id=organisation.id, purpose=PURPOSE_REGISTRATION,
            destination=account.identifier_normalised, locale="bn",
            service="patient", actor_id=account.id, actor_role="patient")
        # The audit row of a refusal is the record of it: commit before raising.
        session.commit()
        if outcome.state != "pending":
            raise HTTPException(
                outcome.status_code,
                DETAILS.get(outcome.reason, outcome.reason or "REFUSED"))
        return JSONResponse(status_code=202, content={
            "state": outcome.state,
            "channel": outcome.channel,
            "destination_masked": outcome.destination_masked,
            "expires_at": (outcome.expires_at.isoformat()
                           if outcome.expires_at else ""),
            "delivery": "sent",
            "account_status": account.status,
        })
    except HTTPException:
        session.rollback()
        raise
    finally:
        session.close()


@router.post("/api/v1/self/verification/challenges/confirm")
def confirm_verification(data: ChallengeConfirm):
    session = SessionFactory()
    try:
        organisation, account = _account_for(session, data.organization_id,
                                             data.mobile)
        # An unknown contact and a wrong code are the same answer: this route
        # never says whether an account exists.
        if organisation is None or account is None:
            raise HTTPException(400, "INVALID_CODE")

        outcome = confirm_challenge(
            session, owner_kind=OWNER_PATIENT, owner_id=account.id,
            organization_id=organisation.id, purpose=PURPOSE_REGISTRATION,
            code=data.code, current_destination=account.identifier_normalised,
            service="patient", actor_id=account.id, actor_role="patient")
        if outcome.state != STATE_VERIFIED:
            # Attempts, supersession and the refusal audit are all real: keep them.
            session.commit()
            raise HTTPException(
                outcome.status_code,
                DETAILS.get(outcome.reason, outcome.reason or "REFUSED"))

        # Completion writes the verified fact and nothing further.  Linkage to a
        # patient record is the staff-confirmed step (VS-08).
        if account.contact_verified_at is None:
            account.contact_verified_at = _now()
        if account.status == "pending_verification":
            account.status = "pending_patient_link"
        session.commit()
        return {
            "state": outcome.state,
            "account_status": account.status,
            "contact_verified_at": account.contact_verified_at.isoformat(),
            "channel": outcome.channel,
            "destination_masked": outcome.destination_masked,
        }
    except HTTPException:
        session.rollback()
        raise
    finally:
        session.close()
