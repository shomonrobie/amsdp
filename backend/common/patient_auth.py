"""VS-08 patient principal authentication — separate from the staff plane.

Architecture V1.3.3 §I.7.3/§I.7.6: a patient account is its own principal
domain, authenticates with its own token (``principal='patient'``) and owns a
disjoint ``self.*`` capability namespace.  ``require_patient`` applies the
activation predicate on **every** request:

    status = 'active'
    AND contact_verified_at IS NOT NULL
    AND patient_id IS NOT NULL
    AND patient_link_confirmed_at IS NOT NULL
    AND organizations.patient_self_service_enabled = true

The organisation flag is re-read from the database every time (never cached in
the token), so switching it off refuses existing patient tokens on the very
next request without rewriting any ``patient_accounts`` row.  A staff token is
refused by construction because it carries no ``principal='patient'`` claim.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from .auth import _ALGO, _SECRET, bearer_scheme, decode_token
from .database import SessionFactory
from .models import Organization, PatientAccount

PATIENT_PRINCIPAL = "patient"
PATIENT_ROLE = "patient"
DEFAULT_TOKEN_HOURS = 2


class PatientAuthContext:
    """The authenticated patient's own scope — never a staff capability."""

    def __init__(self, account_id: str, organization_id: str, patient_id: str,
                 token_payload: dict):
        self.account_id = account_id
        self.organization_id = organization_id
        self.patient_id = patient_id
        self.token_payload = token_payload
        self.principal = PATIENT_PRINCIPAL
        self.role = PATIENT_ROLE


def mint_patient_token(account: PatientAccount, *,
                       hours: int = DEFAULT_TOKEN_HOURS) -> str:
    """Sign the patient-plane token for an already-active account.

    Called only by the verification/login completion path once the activation
    predicate holds.  It is not a public endpoint: no route may mint a patient
    token without the verified-contact and linkage facts.
    """
    payload = {
        "sub": account.id,
        "org": account.organization_id,
        "principal": PATIENT_PRINCIPAL,
        "role": PATIENT_ROLE,
        "ver": int(account.token_version or 1),
        "exp": int((datetime.now(timezone.utc)
                    + timedelta(hours=hours)).timestamp()),
    }
    return jwt.encode(payload, _SECRET, algorithm=_ALGO)


def require_patient(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> PatientAuthContext:
    """FastAPI dependency: an active, linked patient in an enabled organisation."""
    if credentials is None:
        raise HTTPException(401, "authentication required")
    payload = decode_token(credentials.credentials)
    uid = payload.get("sub")
    org = payload.get("org")
    if not uid or not org:
        raise HTTPException(401, "invalid token claims")
    if payload.get("principal") != PATIENT_PRINCIPAL:
        # A staff token on a patient route is a refusal, never a widening.
        raise HTTPException(403, "patient principal required")

    session = SessionFactory()
    try:
        account = session.query(PatientAccount).filter(
            PatientAccount.id == uid,
            PatientAccount.organization_id == org,
        ).first()
        if account is None:
            raise HTTPException(403, "account is not active")
        if (account.status != "active"
                or account.contact_verified_at is None
                or account.patient_id is None
                or account.patient_link_confirmed_at is None):
            raise HTTPException(403, "account is not active")
        if int(payload.get("ver") or 0) != int(account.token_version or 1):
            raise HTTPException(401, "token expired")
        organisation = session.query(Organization).filter(
            Organization.id == org).first()
        if organisation is None or not organisation.patient_self_service_enabled:
            raise HTTPException(403, "SELF_SERVICE_DISABLED")
        return PatientAuthContext(
            account_id=account.id,
            organization_id=account.organization_id,
            patient_id=account.patient_id,
            token_payload=payload,
        )
    finally:
        session.close()
