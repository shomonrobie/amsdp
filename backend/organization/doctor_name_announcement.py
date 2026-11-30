"""Include Doctor's Name in Queue Announcements — policy API (2026-11-30).

Product owner decision, 2026-11-30, **supersedes OD-3 / ANN-007** — the earlier
rule that deliberately kept a doctor's name out of the audible queue announcement.
The supersession is recorded in the decision log; the restriction itself is kept
visible in the QUE-006 document set and marked *superseded*, not erased.

Three authorities, three surfaces, one resolver
(:func:`common.config.get_doctor_name_announcement_config`):

===============================  =========================  ===============
authority                        surface                    capability
===============================  =========================  ===============
AMSDP Admin (platform)           ``/api/v1/platform/...``   ``platform.admin``
Organization Admin (org-wide)    ``/api/v1/orgs/{id}/...``  ``org.manage``
Branch override (inherit/on/off) ``.../branches/{bid}/...`` ``org.manage``
===============================  =========================  ===============

**Reads are wider than writes, deliberately.** Every authenticated member of the
organization may read the effective policy — the queue screen has to know whether
a branch announces names, and the value is operational policy, not personal or
tenant data. Writes need the capability that authority holds. A foreign
``org_id``/``branch_id`` is a non-disclosing **404**, never 403 (§3).

**An Organization Admin's decision is never silently overwritten.** The two
organization-scope authorities own separate slots in the stored block, so an
AMSDP Admin default written after an Organization Admin decision changes the
*platform* slot only; the Organization Admin's value stays in force and the view
reports both, with provenance.

**Nothing about the announcement is decided by the client.** The queuing service
resolves the effective value server-side
(``queuing/announcement_policy.py``) and publishes ``include_doctor_name`` on
every queue entry; a request body can never enable a name.
"""

from datetime import datetime, timezone
from typing import List, Literal, Optional, Union

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, field_validator

from common.audit import record_audit, record_platform_audit
from common.auth import AuthContext, get_current_user, require_permission
from common.config import (
    DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY,
    DOCTOR_NAME_ANNOUNCEMENT_DEFAULT,
    DOCTOR_NAME_ANNOUNCEMENT_INHERIT,
    DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION,
    DOCTOR_NAME_ANNOUNCEMENT_PLATFORM,
    doctor_name_announcement_org_effective,
    get_doctor_name_announcement_config,
    merge_doctor_name_announcement_config,
)
from common.database import SessionFactory
from common.models import Branch, Organization

#: Organization-scope surface: read is wider than write (see module docstring).
router = APIRouter(
    prefix="/api/v1/orgs/{org_id}/doctor-name-announcement-config",
    tags=["doctor-name-announcement-config"])

#: Branch override surface — the branch's own override, never the org's value.
branch_router = APIRouter(
    prefix=("/api/v1/orgs/{org_id}/branches/{branch_id}"
            "/doctor-name-announcement-config"),
    tags=["doctor-name-announcement-config"])

#: Platform surface — the AMSDP Admin's organization-level policy.
platform_router = APIRouter(
    prefix="/api/v1/platform/doctor-name-announcement-config",
    tags=["doctor-name-announcement-config"])


class OrganizationPolicyUpdate(BaseModel):
    """An Organization Admin's organization-wide decision."""

    include_doctor_name: Optional[bool] = None

    @field_validator("include_doctor_name", mode="before")
    @classmethod
    def _a_real_boolean(cls, value):
        """Refuse what Pydantic would otherwise coerce.

        Lax mode turns ``"true"``, ``"yes"``, ``"on"`` and ``1`` into ``True``,
        which would let a malformed body enable a spoken doctor name. The
        documented contract is *strictly* a boolean, ``422`` otherwise, and
        ``_strict_flag`` cannot enforce it once the value is already a ``bool``.
        """
        if value is None or isinstance(value, bool):
            return value
        raise ValueError("include_doctor_name must be true or false")


class BranchPolicyUpdate(BaseModel):
    """A branch's override: ``true``, ``false`` or ``"inherit"``."""

    include_doctor_name: Union[bool, Literal["inherit"], None] = None

    @field_validator("include_doctor_name", mode="before")
    @classmethod
    def _a_real_decision(cls, value):
        """As above: a coerced ``"on"`` or ``1`` is a malformed body, not a yes."""
        if (value is None or isinstance(value, bool)
                or value == DOCTOR_NAME_ANNOUNCEMENT_INHERIT):
            return value
        raise ValueError(
            'include_doctor_name must be true, false or "inherit"')


class PlatformPolicyUpdate(BaseModel):
    """The AMSDP Admin's policy for one organization or for all of them."""

    include_doctor_name: Union[bool, Literal["inherit"], None] = None
    organization_ids: Optional[List[str]] = None

    @field_validator("include_doctor_name", mode="before")
    @classmethod
    def _a_real_decision(cls, value):
        """Same rule as the branch surface — this one governs every tenant."""
        if (value is None or isinstance(value, bool)
                or value == DOCTOR_NAME_ANNOUNCEMENT_INHERIT):
            return value
        raise ValueError(
            'include_doctor_name must be true, false or "inherit"')


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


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


def _branch_or_404(session, org_id: str, branch_id: str) -> Branch:
    """A branch of *this* organization, or a non-disclosing 404."""
    branch = session.query(Branch).filter(
        Branch.id == branch_id,
        Branch.organization_id == org_id,
    ).first()
    if branch is None:
        raise HTTPException(404, "branch not found")
    return branch


def _strict_flag(value) -> bool:
    """A real boolean, or 422. A malformed body never enables a spoken name."""
    if isinstance(value, bool):
        return value
    raise HTTPException(422, "include_doctor_name must be true or false")


def _branch_flag(value):
    """``True``/``False`` for an override, ``None`` for "inherit"."""
    if isinstance(value, bool):
        return value
    if value == DOCTOR_NAME_ANNOUNCEMENT_INHERIT:
        return None
    raise HTTPException(422,
                        'include_doctor_name must be true, false or "inherit"')


def _provenance(config) -> dict:
    """Who last wrote *this* scope's slot, and when."""
    block = (config or {}).get(DOCTOR_NAME_ANNOUNCEMENT_CONFIG_KEY)
    block = block if isinstance(block, dict) else {}
    updated_at = block.get("updated_at")
    updated_by = block.get("updated_by")
    return {
        "updated_at": updated_at if isinstance(updated_at, str) else "",
        "updated_by": updated_by if isinstance(updated_by, str) else "",
    }


def _branch_view(org: Organization, branch: Branch) -> dict:
    """One branch's override, its effective value, and what it inherits."""
    resolved = get_doctor_name_announcement_config(org.config, branch.config)
    return {
        "branch_id": branch.id,
        "branch_name": branch.name,
        "branch_code": branch.code,
        "include_doctor_name": resolved["include_doctor_name"],
        "source": resolved["source"],
        # "inherit" | "enabled" | "disabled" — inherit is a state, not a default.
        "branch_value": resolved["branch_value"],
        "branch_overrides_organization": resolved["branch_overrides_organization"],
        "organization_include_doctor_name":
            resolved["organization_include_doctor_name"],
        "organization_source": resolved["organization_source"],
        "default_include_doctor_name": resolved["default_include_doctor_name"],
        **_provenance(branch.config),
    }


def _summary(branches: List[dict]) -> dict:
    """How many branches override, and what the branches actually announce."""
    return {
        "total": len(branches),
        "override_enabled": sum(1 for b in branches
                                if b["branch_value"] == "enabled"),
        "override_disabled": sum(1 for b in branches
                                 if b["branch_value"] == "disabled"),
        "inheriting": sum(1 for b in branches
                          if b["branch_value"] == DOCTOR_NAME_ANNOUNCEMENT_INHERIT),
        "effective_enabled": sum(1 for b in branches if b["include_doctor_name"]),
    }


def _organization_view(org: Organization, branches=None) -> dict:
    """The organization-scope policy, optionally with every branch resolved."""
    resolved = get_doctor_name_announcement_config(org.config, None)
    view = {
        "organization_id": org.id,
        "organization_name": org.name,
        "facility_type": org.facility_type,
        # The effective organization-wide value: the Organization Admin's
        # decision, else the AMSDP Admin's policy, else disabled.
        "include_doctor_name": resolved["include_doctor_name"],
        "source": resolved["source"],
        "default_include_doctor_name": resolved["default_include_doctor_name"],
        # The two authorities' own slots, with provenance — an administrator can
        # see that their decision is in force even after a platform write.
        "organization": resolved["organization"],
        "platform": resolved["platform"],
    }
    if branches is not None:
        rows = [_branch_view(org, branch) for branch in branches]
        view["branches"] = rows
        view["branch_summary"] = _summary(rows)
    return view


def _branches_of(session, org_id: str) -> List[Branch]:
    return (session.query(Branch)
            .filter(Branch.organization_id == org_id)
            .order_by(Branch.name)
            .all())


def _org_policy_state(org: Organization) -> dict:
    """The auditable before/after shape of an organization-scope change."""
    value, source = doctor_name_announcement_org_effective(org.config)
    return {"include_doctor_name": bool(value), "source": source}


# ---------------------------------------------------------------------------
# Organization Admin — organization-wide value
# ---------------------------------------------------------------------------

@router.get("")
def get_organization_policy(
        org_id: str, auth: AuthContext = Depends(get_current_user)):
    """The effective organization-wide value and every branch's own override.

    Open to any authenticated member of the organization: the queue screen has to
    know whether names are announced, and this is operational policy rather than
    personal or tenant data. Each branch row reports both its override state
    (``inherit``/``enabled``/``disabled``) and the value it resolves to.
    """
    _scoped_org(auth, org_id)
    session = SessionFactory()
    try:
        return _organization_view(_org_or_404(session, org_id),
                                  _branches_of(session, org_id))
    finally:
        session.close()


@router.put("")
def update_organization_policy(
        org_id: str, data: OrganizationPolicyUpdate,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    """Set the organization-wide value; audited with its before/after values.

    Only the Organization Admin's own slot is written, so this decision survives
    any later AMSDP Admin write and stays in force until the Organization Admin
    changes it or clears it.
    """
    _scoped_org(auth, org_id)
    value = _strict_flag(data.include_doctor_name)

    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        before = _org_policy_state(org)
        org.config = merge_doctor_name_announcement_config(
            org.config, value, scope=DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION,
            actor=auth.user_id, at=_now())
        after = _org_policy_state(org)
        record_audit(session, service="organization", org_id=org_id,
                     action="doctor_name_announcement_config.updated",
                     target_type="organization", target_id=org_id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     before=before, after=after,
                     reason="include doctor's name in queue announcements")
        session.commit()
        return _organization_view(org, _branches_of(session, org_id))
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

@router.delete("/organization")
def clear_organization_policy(
        org_id: str,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    """Withdraw the organization-wide decision and follow the platform policy.

    The organization has no "off" of its own any more, which is different from an
    explicit ``false``: the effective value becomes the AMSDP Admin's policy, or
    the safe default when the platform has none. The withdrawal is audited.
    """
    _scoped_org(auth, org_id)

    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        before = _org_policy_state(org)
        org.config = merge_doctor_name_announcement_config(
            org.config, None, scope=DOCTOR_NAME_ANNOUNCEMENT_ORGANIZATION,
            actor=auth.user_id, at=_now())
        after = _org_policy_state(org)
        record_audit(session, service="organization", org_id=org_id,
                     action="doctor_name_announcement_config.cleared",
                     target_type="organization", target_id=org_id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     before=before, after=after,
                     reason="organization-wide decision withdrawn")
        session.commit()
        return _organization_view(org, _branches_of(session, org_id))
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Branch override — inherit / enabled / disabled
# ---------------------------------------------------------------------------

@branch_router.get("")
def get_branch_policy(
        org_id: str, branch_id: str,
        auth: AuthContext = Depends(get_current_user)):
    """One branch's override and the value it resolves to."""
    _scoped_org(auth, org_id)
    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        return _branch_view(org, _branch_or_404(session, org_id, branch_id))
    finally:
        session.close()


@branch_router.put("")
def update_branch_policy(
        org_id: str, branch_id: str, data: BranchPolicyUpdate,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    """Set, change or clear one branch's override.

    ``inherit`` is not "disabled": it removes the branch's own value, so the
    branch follows the organization — including a later change to it. An explicit
    ``enabled``/``disabled`` stays effective when the organization value changes.
    """
    _scoped_org(auth, org_id)
    value = _branch_flag(data.include_doctor_name)

    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        branch = _branch_or_404(session, org_id, branch_id)
        before = _branch_view(org, branch)
        branch.config = merge_doctor_name_announcement_config(
            branch.config, value, scope="branch",
            actor=auth.user_id, at=_now())
        after = _branch_view(org, branch)
        record_audit(session, service="organization", org_id=org_id,
                     branch_id=branch.id,
                     action="doctor_name_announcement_config.branch_updated",
                     target_type="branch", target_id=branch.id,
                     actor_id=auth.user_id, actor_role=auth.role,
                     before={"branch_value": before["branch_value"],
                             "include_doctor_name": before["include_doctor_name"],
                             "source": before["source"]},
                     after={"branch_value": after["branch_value"],
                            "include_doctor_name": after["include_doctor_name"],
                            "source": after["source"]},
                     reason="branch override for include doctor's name")
        session.commit()
        return _branch_view(org, branch)
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()




# ---------------------------------------------------------------------------
# AMSDP Admin — the platform's organization-level policy
# ---------------------------------------------------------------------------

def _platform_state(org: Organization) -> dict:
    """One organization's platform slot and what that resolves to."""
    resolved = get_doctor_name_announcement_config(org.config, None)
    return {
        "platform_value": resolved["platform"]["value"],
        "include_doctor_name": resolved["include_doctor_name"],
        "source": resolved["source"],
    }


def _platform_rows(session) -> list:
    """Every organization, with both authority slots and the branch outcome."""
    orgs = session.query(Organization).order_by(Organization.name).all()
    branches = session.query(Branch).all()
    by_org = {}
    for branch in branches:
        by_org.setdefault(branch.organization_id, []).append(branch)

    rows = []
    for org in orgs:
        view = _organization_view(org, by_org.get(org.id, []))
        rows.append({
            "organization_id": org.id,
            "organization_name": org.name,
            "facility_type": view["facility_type"],
            "platform_value": view["platform"]["value"],
            "platform_updated_at": view["platform"]["updated_at"],
            "organization_value": view["organization"]["value"],
            "organization_updated_at": view["organization"]["updated_at"],
            "include_doctor_name": view["include_doctor_name"],
            "source": view["source"],
            # The platform policy is not in force here *because the Organization
            # Admin decided otherwise*. Surfaced, never silently overridden.
            "organization_overrides_platform":
                view["organization"]["value"] is not None,
            "branches": view["branch_summary"],
        })
    return rows


def _platform_view(session) -> dict:
    rows = _platform_rows(session)
    return {
        "default_include_doctor_name": DOCTOR_NAME_ANNOUNCEMENT_DEFAULT,
        "organizations": rows,
        "summary": {
            "organizations": len(rows),
            "with_platform_policy": sum(1 for r in rows
                                        if r["platform_value"] is not None),
            "with_organization_decision": sum(
                1 for r in rows if r["organization_value"] is not None),
            "announcing": sum(1 for r in rows if r["include_doctor_name"]),
        },
    }


@platform_router.get("")
def get_platform_policy(
        auth: AuthContext = Depends(require_permission("platform.admin"))):
    """The AMSDP Admin's view: the safe default and every organization's state.

    Each row separates the three authorities, so the administrator can see where
    their policy is in force and where an Organization Admin's decision takes
    precedence over it.
    """
    session = SessionFactory()
    try:
        return _platform_view(session)
    finally:
        session.close()



@platform_router.put("")
def update_platform_policy(
        data: PlatformPolicyUpdate,
        auth: AuthContext = Depends(require_permission("platform.admin"))):
    """Set the platform's organization-level policy, for one organization or all.

    ``include_doctor_name`` is ``true``, ``false``, or ``"inherit"`` to withdraw
    the platform policy and let the safe default apply. ``organization_ids``
    omitted means **every** organization; ids that do not exist are refused with a
    non-disclosing 404 rather than skipped, so a typo cannot look like success.

    Only the ``platform`` slot is written. An Organization Admin's own decision is
    untouched and remains in force — the requirement that it must not be silently
    overwritten by an AMSDP Admin configuration.
    """
    value = _branch_flag(data.include_doctor_name)

    session = SessionFactory()
    try:
        query = session.query(Organization).order_by(Organization.name)
        requested = None
        if data.organization_ids is not None:
            requested = [str(item) for item in data.organization_ids
                         if isinstance(item, str)]
            if not requested:
                raise HTTPException(422, "organization_ids must not be empty")
            query = query.filter(Organization.id.in_(requested))

        targets = query.all()
        if requested is not None and {org.id for org in targets} != set(requested):
            raise HTTPException(404, "organization not found")
        if not targets:
            raise HTTPException(422, "no organizations to update")

        before = {"platform_values":
                  {org.id: _platform_state(org)["platform_value"]
                   for org in targets}}
        for org in targets:
            org.config = merge_doctor_name_announcement_config(
                org.config, value, scope=DOCTOR_NAME_ANNOUNCEMENT_PLATFORM,
                actor=auth.user_id, at=_now())
        after = {"platform_values":
                 {org.id: _platform_state(org)["platform_value"]
                  for org in targets},
                 "effective_values":
                 {org.id: _platform_state(org)["include_doctor_name"]
                  for org in targets}}

        record_platform_audit(
            session, service="organization",
            action="doctor_name_announcement_config.platform_updated",
            target_type="platform_policy",
            target_id="doctor-name-announcement-config",
            actor_id=auth.user_id, actor_role=auth.role,
            before=before, after=after,
            reason="platform policy for include doctor's name")
        session.commit()

        view = _platform_view(session)
        view["updated"] = len(targets)
        return view
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

