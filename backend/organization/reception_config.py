"""Reception optionality settings API (VS-05, `POB-05`).

`POB-05` makes reception an **optional** role per organisation.  This module is
the administrative surface for that setting: an authorised tenant administrator
may disable reception for the organisation, after which the receptionist
capability is refused server-side (``common.auth.AuthContext.has_capability``).

Routes are prefixed ``/api/v1/orgs/{org_id}/reception-config`` and follow the
sibling configuration surfaces (``doctor-directory-config``, ``walk-in-config``)
exactly:

* the organization is resolved from the token, and a foreign ``org_id`` is a
  **non-disclosing 404** (``_scoped_org``), never 403;
* ``GET`` is gated on ``facility.read`` — the read half every tenant role holds
  — so a member can see whether reception is in force before rendering;
* ``PUT`` needs ``org.manage``: the setting is organization-wide, so a branch
  administrator, a doctor or an assistant cannot change it;
* every accepted change writes an audit row with before/after values, and a
  save that changes nothing writes no row at all;
* the act is **prospective only**: no staff row, assignment or history row is
  touched.  An existing receptionist simply holds no capability while it is off,
  and the assignment stays readable in history (`POB-12`).

Storage is the existing ``organizations.config`` JSON — no new table and no
migration (``common.config``).  A missing key resolves to **enabled**, which is
the behaviour every existing tenant already has.
"""

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from common.audit import record_audit
from common.auth import AuthContext, require_permission
from common.config import (get_reception_config, merge_reception_config)
from common.database import SessionFactory
from common.models import Organization

router = APIRouter(prefix="/api/v1/orgs/{org_id}/reception-config",
                   tags=["reception-config"])


class ReceptionConfigUpdate(BaseModel):
    """The one field an administrator may set (the rest is derived, never sent)."""

    enabled: Optional[bool] = None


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


def _view(org_id: str, org_config) -> dict:
    config = get_reception_config(org_config)
    return {"organization_id": org_id, "reception": {"enabled": config["enabled"]}}


@router.get("")
def get_reception_config_endpoint(
        org_id: str,
        auth: AuthContext = Depends(require_permission("facility.read"))):
    """Whether reception is enabled for this organisation."""
    _scoped_org(auth, org_id)
    session = SessionFactory()
    try:
        return _view(org_id, _org_or_404(session, org_id).config)
    finally:
        session.close()


@router.put("")
def update_reception_config_endpoint(
        org_id: str, data: ReceptionConfigUpdate,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    """Enable or disable reception for the organisation.  Server-validated."""
    _scoped_org(auth, org_id)
    if data.enabled is None:
        raise HTTPException(422, "no changes supplied")

    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        before = get_reception_config(org.config)
        if before["enabled"] == bool(data.enabled):
            # A no-op save is not a change: no audit row for nothing happened.
            return _view(org_id, org.config)

        new_config = merge_reception_config(org.config, {"enabled": bool(data.enabled)})
        new_config["reception"]["updated_at"] = datetime.now(timezone.utc).isoformat()
        new_config["reception"]["updated_by"] = auth.user_id
        org.config = new_config
        after = get_reception_config(new_config)

        record_audit(session, service="organization", org_id=org_id,
                     action="reception_config.updated",
                     target_type="organization", target_id=org_id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     before={"enabled": before["enabled"]},
                     after={"enabled": after["enabled"]},
                     reason="reception optionality")
        session.commit()
        return _view(org_id, org.config)
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
