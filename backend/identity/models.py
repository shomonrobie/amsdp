"""AMSDP Identity & Access Service — Pydantic models.

Shared DB model is in backend/common/models.py (StaffUser).
These are API-layer schemas.
"""

from pydantic import BaseModel
from typing import Optional
import os

# Secret and token configuration
# Production must always set AMSDP_JWT_SECRET.  The fallback is for
# local dev only; the application refuses to start without a secret
# in non-dev environments.
_SECRET = os.environ.get("AMSDP_JWT_SECRET")
if not _SECRET:
    _env = os.environ.get("AMSDP_ENV", "development")
    if _env != "development":
        raise RuntimeError(
            "AMSDP_JWT_SECRET is not set. "
            "A secure random secret is required in non-development environments."
        )
    _SECRET = "dev-synthetic-key-replace-in-prod"
_ALGO = "HS256"
_TOKEN_HOURS = 12

class StaffUserCreate(BaseModel):
    organization_id: str
    branch_id: Optional[str] = None
    username: str
    password: str
    display_name: str
    role: str
    email: Optional[str] = None
    mobile: Optional[str] = None
    locale: str = "en"

class StaffUserLogin(BaseModel):
    username: str
    password: str

class StaffUserUpdate(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    mobile: Optional[str] = None
    locale: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None

class StaffUserResponse(BaseModel):
    id: str
    organization_id: str
    branch_id: Optional[str] = None
    username: str
    display_name: str
    role: str
    locale: str
    status: str

class TokenResponse(BaseModel):
    token: str
    user: StaffUserResponse

class PermissionCheck(BaseModel):
    user_id: str
    resource: str
    context: dict = {}


class StaffUserCreate(BaseModel):
    organization_id: str
    branch_id: Optional[str] = None
    doctor_id: Optional[str] = None
    # PO-RBAC-01: explicit doctor assignments (assistant may have multiple).
    # ``doctor_ids`` takes precedence over the legacy single ``doctor_id``.
    doctor_ids: Optional[list[str]] = None
    username: str
    password: str
    display_name: str
    role: str
    email: Optional[str] = None
    mobile: Optional[str] = None
    locale: str = "en"

class StaffUserLogin(BaseModel):
    username: str
    password: str

class StaffUserUpdate(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    mobile: Optional[str] = None
    locale: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None
    # MP-19: the branch a staff member's scope is derived from.  ``None`` means
    # *unchanged* (the PATCH convention on this endpoint); the empty string means
    # *clear* — organization-wide scope.  Anything else must name a branch of the
    # same organization.
    branch_id: Optional[str] = None
    # PO-RBAC-01: replace the full set of assigned doctors when provided.
    doctor_ids: Optional[list[str]] = None
    doctor_id: Optional[str] = None

class StaffUserResponse(BaseModel):
    id: str
    organization_id: str
    branch_id: Optional[str] = None
    doctor_id: Optional[str] = None
    # PO-RBAC-01: all active doctor assignments for this staff member.
    doctor_ids: Optional[list[str]] = None
    username: str
    display_name: str
    role: str
    locale: str
    status: str
    # MP-19: the staff administration screen edits these, so they must survive a
    # read-modify-write round trip.  Optional for older callers.
    email: Optional[str] = None
    mobile: Optional[str] = None
    # VS-05 (`POB-05`): for a receptionist, whether reception is enabled for
    # this organisation.  ``False`` tells the browser not to offer receptionist
    # surfaces — the server refuses the capability either way.  ``None`` for
    # every other role (the setting does not apply to them).
    reception_enabled: Optional[bool] = None


class TokenResponse(BaseModel):
    token: str
    user: StaffUserResponse

class PermissionCheck(BaseModel):
    user_id: str
    resource: str
    context: dict = {}


# DR-WORK-03 — one active branch per session, chosen from the principal's
# permitted set (Product Owner approval, 2026-12-03).  The chosen branch is a
# *claim* until the server has checked it against the permitted branches; only
# then is a token re-issued.  Declared last so it extends the *effective*
# ``TokenResponse``/``StaffUserResponse`` — both are declared twice above for
# historical reasons, and the later definition is the one the app uses.
class BranchSwitchRequest(BaseModel):
    branch_id: str


class BranchSwitchResponse(TokenResponse):
    """The re-issued token plus the context the picker needs to render itself."""

    #: The branch the new token now carries — never the client's copy of it.
    active_branch_id: str
    #: Every branch this principal may switch to, as the server computed it.
    permitted_branches: list[dict] = []
