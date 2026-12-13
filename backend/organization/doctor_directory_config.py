"""Doctor-directory visibility settings API (P-DRS-3, 2026-12-02).

The Product Owner approved the setting as **administrator-configurable**: an
authorized administrator chooses between ``own_profile_only`` (the default) and
``branch_directory_read_only``, and a doctor cannot change it.

Routes are prefixed ``/api/v1/orgs/{org_id}/doctor-directory-config`` and follow
the sibling configuration surfaces (``notification-config``, ``walk-in-config``,
``appointment-config``) exactly:

* the organization is resolved from the token, and a foreign ``org_id`` is a
  **non-disclosing 404** (``_scoped_org``), never 403;
* ``GET`` is open to any member of the organization — the doctors screen has to
  know which mode is in force before it renders, and hiding the control from a
  role that may not write it is not authorization;
* ``PUT`` needs ``org.manage``.  The setting is **organization-wide** (it lives
  on ``organizations.config``), so it takes the organization-wide capability,
  the same one BR §25 gives the facility administrator for the walk-in policy.
  A doctor, an assistant and a branch administrator do not hold it;
* every accepted change is written to the audit trail with its before/after
  values, and a save that changes nothing writes no row at all.

Storage is the existing ``organizations.config`` JSON — no new table and no
migration.  An organization without the key (every existing one) resolves to
``own_profile_only``.
"""

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from common import doctor_directory as policy
from common.audit import record_audit
from common.auth import AuthContext, require_permission
from common.database import SessionFactory
from common.models import Organization

router = APIRouter(prefix="/api/v1/orgs/{org_id}/doctor-directory-config",
                   tags=["doctor-directory-config"])


class DoctorDirectoryConfigUpdate(BaseModel):
    """The one field an administrator may set.

    Deliberately narrow: no organization id, no actor and no timestamp — all
    three are derived from the token and the clock, so they cannot be forged.
    """

    visibility: Optional[str] = None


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


@router.get("")
def get_doctor_directory_config_endpoint(
        org_id: str,
        # WPA-1 F-2.5: a configuration **read** declares the capability every
        # tenant role already holds (`facility.read`), so the gate is explicit
        # without changing any role's reach.  Its write below stays `org.manage`.
        auth: AuthContext = Depends(require_permission("facility.read"))):
    """The effective mode, the approved modes and the last change's provenance."""
    _scoped_org(auth, org_id)
    session = SessionFactory()
    try:
        return policy.public_view(org_id, _org_or_404(session, org_id).config)
    finally:
        session.close()


@router.put("")
def update_doctor_directory_config_endpoint(
        org_id: str, data: DoctorDirectoryConfigUpdate,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    """Change the mode.  Validated server-side; the UI is never the boundary."""
    _scoped_org(auth, org_id)
    updates = {"visibility": data.visibility} if data.visibility is not None else {}
    errors = policy.validate_updates(updates)
    if errors:
        raise HTTPException(422, "; ".join(errors))
    if not updates:
        raise HTTPException(422, "no changes supplied")

    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        before = policy.get_doctor_directory_config(org.config)
        if before["visibility"] == updates["visibility"]:
            # A no-op save is not a change: storing the same value again would
            # append an audit row that says nothing happened.
            return policy.public_view(org_id, org.config)

        new_config = policy.merge_doctor_directory_config(org.config, updates)
        new_config[policy.CONFIG_KEY]["updated_at"] = datetime.now(
            timezone.utc).isoformat()
        new_config[policy.CONFIG_KEY]["updated_by"] = auth.user_id
        org.config = new_config
        after = policy.get_doctor_directory_config(new_config)

        record_audit(session, service="organization", org_id=org_id,
                     action="doctor_directory_config.updated",
                     target_type="organization", target_id=org_id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     before={"visibility": before["visibility"]},
                     after={"visibility": after["visibility"]},
                     reason="doctor directory visibility")
        session.commit()
        return policy.public_view(org_id, org.config)
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
