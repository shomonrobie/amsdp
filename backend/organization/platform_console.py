"""VS-11 — platform console, tenant-consented support grants and tenant settings.

Platform plane (``platform.admin``):
* ``GET /api/v1/platform/organizations`` — organisation metadata only;
* ``GET /api/v1/platform/health`` — database reachability and platform counts;
* ``POST /api/v1/platform/support-grants`` — request a time-boxed grant;
* ``GET /api/v1/platform/support-grants`` — grant metadata;
* ``GET /api/v1/platform/organizations/{org_id}/business-summary`` — aggregated
  tenant counts, reachable **only** with an active, tenant-consented grant
  supplied in ``X-AMSDP-Support-Access``.

Tenant plane (``org.manage``):
* ``GET /api/v1/orgs/{org_id}/support-grants`` — list this tenant's grants;
* ``POST /api/v1/orgs/{org_id}/support-grants/{grant_id}/consent`` — accept a
  pending grant, setting a bounded expiry (1–60 minutes);
* ``POST /api/v1/orgs/{org_id}/support-grants/{grant_id}/revoke`` — end it;
* ``GET /api/v1/orgs/{org_id}/settings-summary`` — the listed toggles with their
  plain-language effects in Bangla and English.

Every grant event is audited in the target tenant's trail and in
``platform_audit_events``; an expired grant cannot be renewed silently.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, text

from common.audit import record_audit, record_platform_audit
from common.auth import (PLATFORM_ADMIN, PLATFORM_CROSS_ORG, AuthContext,
                         get_current_user, require_permission)
from common.config import get_queue_calling_config, get_reception_config
from common.database import SessionFactory
from common.denial_audit import DOMAIN_DENIAL_HEADER
from common.doctor_directory import get_doctor_directory_config
from common.models import (Appointment, Branch, Doctor, Organization, Patient,
                           PlatformSupportGrant, QueueEntry, StaffUser)

router = APIRouter(tags=["platform-console"])

MODULES = ("tenant_summary",)
MAX_MINUTES = 60


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _tenant_org(auth: AuthContext, org_id: str) -> str:
    """Tenant-only gate for grant consent/listing: platform may not consent."""
    if auth.organization_id == org_id and not auth.is_super_admin:
        return org_id
    raise HTTPException(404, "organization not found")


def _platform_operator(
        auth: AuthContext = Depends(get_current_user)) -> AuthContext:
    """Platform-plane gate (``platform.admin``) for the console routes.

    VS-11 criterion 2: a tenant role cannot reach a platform route and is
    answered **404**, not 403 — the same non-disclosing answer a missing row
    gets, so no tenant can probe the platform plane's shape.  The denial
    middleware records the 404 in the caller's own tenant trail.
    """
    if not auth.has_capability(PLATFORM_ADMIN):
        raise HTTPException(404, "not found")
    return auth


def _platform_support_operator(
        auth: AuthContext = Depends(get_current_user)) -> AuthContext:
    """Support-entry gate (``platform.cross_org``), non-disclosing 404.

    Business records are reachable only with this capability *and* an active,
    tenant-consented grant supplied in ``X-AMSDP-Support-Access``; the grant
    itself is checked by the endpoint.
    """
    if not auth.has_capability(PLATFORM_CROSS_ORG):
        raise HTTPException(404, "not found")
    return auth


def _org_or_404(session, org_id: str) -> Organization:
    org = session.query(Organization).filter(
        Organization.id == org_id).first()
    if org is None:
        raise HTTPException(404, "not found")
    return org


def _grant_view(grant: PlatformSupportGrant) -> dict:
    return {
        "id": grant.id,
        "organization_id": grant.organization_id,
        "module": grant.module,
        "purpose": grant.purpose,
        "status": grant.status,
        "requested_by": grant.requested_by,
        "requested_by_role": grant.requested_by_role,
        "requested_at": str(grant.requested_at or ""),
        "proposed_minutes": grant.proposed_minutes,
        "consented_by": grant.consented_by or "",
        "consented_at": str(grant.consented_at or ""),
        "expires_at": str(grant.expires_at or ""),
        "revoked_by": grant.revoked_by or "",
        "revoked_at": str(grant.revoked_at or ""),
        "ended_at": str(grant.ended_at or ""),
        "ended_reason": grant.ended_reason or "",
    }


class SupportGrantRequest(BaseModel):
    organization_id: str
    module: str = "tenant_summary"
    purpose: str
    minutes: int = 30


class _SystemActor:
    """Synthetic actor for an expiry that happens on a read, not by an act.

    Expiry is a fact about time.  Attributing the exit event to whoever made
    the next read would put a person's name on something they did not do.
    """

    user_id = "system:support-grant-expiry"
    role = "system"


def _audit_grant(session, *, grant: PlatformSupportGrant, action: str,
                 tenant_actor, reason: str = "",
                 before=None, after=None) -> None:
    """Write the event into both the tenant trail and the platform trail.

    *tenant_actor* is the acting ``AuthContext`` — except for a time-based
    expiry, which is written with :class:`_SystemActor`.
    """
    payload = {
        "module": grant.module,
        "organization_id": grant.organization_id,
        "status": grant.status,
        "expires_at": str(grant.expires_at or ""),
    }
    payload.update(after or {})
    record_audit(
        session, service="platform", org_id=grant.organization_id,
        action=action, target_type="support_grant", target_id=grant.id,
        actor_id=tenant_actor.user_id, actor_role=tenant_actor.role,
        before=before, after=payload, reason=reason)
    record_platform_audit(
        session, service="platform", action=action,
        target_type="support_grant", target_id=grant.id,
        actor_id=tenant_actor.user_id, actor_role=tenant_actor.role,
        before=before, after=payload, reason=reason)


def _expire_if_due(session, grant: PlatformSupportGrant) -> bool:
    """Move an active grant past its expiry to ``expired`` and audit the exit.

    Returns True when the row changed.  Called by every grant read path so an
    expired grant cannot keep reporting ``active`` just because nobody tried to
    use it — the exit event is written either way.
    """
    if grant.status != "active" or grant.expires_at is None:
        return False
    expires = grant.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    now = _now()
    if expires > now:
        return False
    grant.status = "expired"
    grant.ended_at = now
    grant.ended_reason = "expired"
    _audit_grant(session, grant=grant, action="platform.support.expired",
                 tenant_actor=_SystemActor(), reason="support grant expired",
                 before={"status": "active"}, after={"status": "expired"})
    return True


def _expire_due_grants(session, rows) -> bool:
    """Sweep a list of grants; True when at least one expired."""
    changed = False
    for row in rows:
        changed = _expire_if_due(session, row) or changed
    return changed


def _deny_grant_access(session, *, auth: AuthContext, org_id: str,
                       grant_id: str, reason: str,
                       tenant_exists: bool = True) -> None:
    """Record a platform-denied tenant read, then fail closed 404.

    A tenant trail row is written only when the organisation exists: a
    non-existent ``org_id`` has no trail to append to (``audit_events`` is a
    child of ``organizations``) and writing one would violate the foreign key.
    The platform trail records the attempt in every case.
    """
    if tenant_exists:
        record_audit(
            session, service="platform", org_id=org_id,
            action="platform.support.denied", target_type="support_grant",
            target_id=grant_id or "none", actor_id=auth.user_id,
            actor_role=auth.role,
            after={"reason": reason, "organization_id": org_id},
            reason=reason)
    record_platform_audit(
        session, service="platform", action="platform.support.denied",
        target_type="organization", target_id=org_id,
        actor_id=auth.user_id, actor_role=auth.role,
        after={"reason": reason, "organization_id": org_id},
        reason=reason)
    session.commit()
    raise HTTPException(
        404, "not found", headers={DOMAIN_DENIAL_HEADER: "1"})


@router.get("/api/v1/platform/organizations")
def platform_list_organizations(
        auth: AuthContext = Depends(_platform_operator)):
    """Organisation metadata and status only — no tenant business rows."""
    session = SessionFactory()
    try:
        orgs = session.query(Organization).order_by(Organization.name).all()
        branch_counts = dict(session.query(
            Branch.organization_id, func.count(Branch.id)).group_by(
            Branch.organization_id).all())
        return {
            "items": [{
                "id": org.id, "name": org.name, "code": org.code,
                "facility_type": org.facility_type,
                "status": org.status or "active",
                "timezone": org.timezone, "locale": org.locale,
                "branch_count": int(branch_counts.get(org.id, 0)),
                "created_at": str(org.created_at or ""),
            } for org in orgs],
            "total": len(orgs),
        }
    finally:
        session.close()


@router.get("/api/v1/platform/health")
def platform_health(
        auth: AuthContext = Depends(_platform_operator)):
    """Platform health: database reachability and organisation metadata counts."""
    session = SessionFactory()
    try:
        session.execute(text("SELECT 1"))
        org_count = session.query(func.count(Organization.id)).scalar() or 0
        active_grants = session.query(func.count(PlatformSupportGrant.id)).filter(
            PlatformSupportGrant.status == "active",
            PlatformSupportGrant.expires_at > _now()).scalar() or 0
        return {"status": "ok", "database": "ok",
                "organizations": int(org_count),
                "active_support_grants": int(active_grants),
                "checked_at": str(_now())}
    except Exception:
        session.rollback()
        return {"status": "degraded", "database": "unavailable",
                "checked_at": str(_now())}
    finally:
        session.close()


@router.post("/api/v1/platform/support-grants", status_code=201)
def request_support_grant(
        data: SupportGrantRequest,
        auth: AuthContext = Depends(_platform_operator)):
    if data.module not in MODULES:
        raise HTTPException(422, "module must be one of " + ", ".join(MODULES))
    purpose = (data.purpose or "").strip()
    if not purpose or len(purpose) > 200:
        raise HTTPException(422, "purpose is required and must be at most 200 characters")
    if data.minutes < 1 or data.minutes > MAX_MINUTES:
        raise HTTPException(
            422, f"support grant duration must be between 1 and {MAX_MINUTES} minutes")
    session = SessionFactory()
    try:
        org = _org_or_404(session, data.organization_id)
        grant = PlatformSupportGrant(
            id=str(uuid.uuid4()), organization_id=org.id,
            module=data.module, purpose=purpose, status="pending_consent",
            requested_by=auth.user_id, requested_by_role=auth.role,
            requested_at=_now(), proposed_minutes=int(data.minutes))
        session.add(grant)
        session.flush()
        _audit_grant(session, grant=grant,
                     action="platform.support.requested", tenant_actor=auth,
                     after={"proposed_minutes": int(data.minutes)},
                     reason=purpose)
        session.commit()
        return _grant_view(grant)
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.get("/api/v1/platform/support-grants")
def platform_list_support_grants(
        organization_id: Optional[str] = None,
        auth: AuthContext = Depends(_platform_operator)):
    session = SessionFactory()
    try:
        q = session.query(PlatformSupportGrant)
        if organization_id:
            q = q.filter(PlatformSupportGrant.organization_id == organization_id)
        rows = q.order_by(PlatformSupportGrant.created_at.desc()).all()
        if _expire_due_grants(session, rows):
            session.commit()
        return {"items": [_grant_view(row) for row in rows],
                "total": len(rows)}
    finally:
        session.close()


@router.get("/api/v1/platform/organizations/{org_id}/business-summary")
def platform_business_summary(
        org_id: str,
        support_access: Optional[str] = Header(
            None, alias="X-AMSDP-Support-Access"),
        auth: AuthContext = Depends(_platform_support_operator)):
    """Aggregated tenant business counts, only through an active grant."""
    session = SessionFactory()
    try:
        org = session.query(Organization).filter(
            Organization.id == org_id).first()
        if org is None:
            _deny_grant_access(session, auth=auth, org_id=org_id,
                               grant_id="", reason="unknown_organization",
                               tenant_exists=False)
        grant = None
        if support_access:
            grant = session.query(PlatformSupportGrant).filter(
                PlatformSupportGrant.id == support_access,
                PlatformSupportGrant.organization_id == org_id,
                PlatformSupportGrant.module == "tenant_summary").first()
        if grant is None:
            _deny_grant_access(session, auth=auth, org_id=org_id,
                               grant_id=support_access or "",
                               reason="support_grant_required")
        if _expire_if_due(session, grant):
            # The exit event is written before the refusal is answered; the
            # denial row then records the refused read itself.
            _deny_grant_access(session, auth=auth, org_id=org_id,
                               grant_id=grant.id, reason="grant_expired")
        if grant.status != "active":
            _deny_grant_access(session, auth=auth, org_id=org_id,
                               grant_id=grant.id,
                               reason=f"grant_{grant.status}")
        counts = {
            "branches": session.query(func.count(Branch.id)).filter(
                Branch.organization_id == org_id).scalar() or 0,
            "staff": session.query(func.count(StaffUser.id)).filter(
                StaffUser.organization_id == org_id).scalar() or 0,
            "doctors": session.query(func.count(Doctor.id)).filter(
                Doctor.organization_id == org_id).scalar() or 0,
            "patients": session.query(func.count(Patient.id)).filter(
                Patient.organization_id == org_id).scalar() or 0,
            "appointments": session.query(func.count(Appointment.id)).filter(
                Appointment.organization_id == org_id).scalar() or 0,
            "queue_entries": session.query(func.count(QueueEntry.id)).filter(
                QueueEntry.organization_id == org_id).scalar() or 0,
        }
        _audit_grant(session, grant=grant, action="platform.support.used",
                     tenant_actor=auth, reason=grant.purpose,
                     after={"counts": counts})
        session.commit()
        return {"organization_id": org.id, "organization_name": org.name,
                "grant_id": grant.id, "module": grant.module,
                "expires_at": str(grant.expires_at or ""), "counts": counts}
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()



@router.get("/api/v1/orgs/{org_id}/support-grants")
def list_tenant_support_grants(
        org_id: str,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    _tenant_org(auth, org_id)
    session = SessionFactory()
    try:
        rows = session.query(PlatformSupportGrant).filter(
            PlatformSupportGrant.organization_id == org_id).order_by(
            PlatformSupportGrant.created_at.desc()).all()
        if _expire_due_grants(session, rows):
            session.commit()
        return {"organization_id": org_id,
                "items": [_grant_view(row) for row in rows],
                "total": len(rows)}
    finally:
        session.close()


@router.post("/api/v1/orgs/{org_id}/support-grants/{grant_id}/consent")
def consent_support_grant(
        org_id: str, grant_id: str,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    _tenant_org(auth, org_id)
    session = SessionFactory()
    try:
        grant = session.query(PlatformSupportGrant).filter(
            PlatformSupportGrant.id == grant_id,
            PlatformSupportGrant.organization_id == org_id,
        ).with_for_update().first()
        if grant is None:
            raise HTTPException(404, "not found")
        if grant.status != "pending_consent":
            # An expired, active or revoked grant cannot be silently renewed:
            # the tenant must receive a new request with a new identity.
            raise HTTPException(409, "GRANT_NOT_PENDING")
        now = _now()
        minutes = min(max(int(grant.proposed_minutes or 1), 1), MAX_MINUTES)
        grant.status = "active"
        grant.consented_by = auth.user_id
        grant.consented_by_role = auth.role
        grant.consented_at = now
        grant.expires_at = now + timedelta(minutes=minutes)
        _audit_grant(session, grant=grant, action="platform.support.granted",
                     tenant_actor=auth, reason=grant.purpose,
                     before={"status": "pending_consent"},
                     after={"status": "active", "minutes": minutes,
                            "expires_at": str(grant.expires_at)})
        session.commit()
        return _grant_view(grant)
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@router.post("/api/v1/orgs/{org_id}/support-grants/{grant_id}/revoke")
def revoke_support_grant(
        org_id: str, grant_id: str,
        auth: AuthContext = Depends(require_permission("org.manage"))):
    _tenant_org(auth, org_id)
    session = SessionFactory()
    try:
        grant = session.query(PlatformSupportGrant).filter(
            PlatformSupportGrant.id == grant_id,
            PlatformSupportGrant.organization_id == org_id,
        ).with_for_update().first()
        if grant is None:
            raise HTTPException(404, "not found")
        if grant.status not in ("pending_consent", "active"):
            raise HTTPException(409, "GRANT_NOT_ACTIVE")
        now = _now()
        previous = grant.status
        grant.status = "revoked"
        grant.revoked_by = auth.user_id
        grant.revoked_at = now
        grant.ended_at = now
        grant.ended_reason = "tenant_revoked"
        _audit_grant(session, grant=grant, action="platform.support.revoked",
                     tenant_actor=auth, reason="tenant revoked support access",
                     before={"status": previous},
                     after={"status": "revoked"})
        session.commit()
        return _grant_view(grant)
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()



def _settings_toggles(org: Organization) -> list[dict]:
    """The tenant settings VS-11 lists, read through their single readers.

    Every entry carries the *effective* value read by the same helper the
    enforcement code uses (``common.config`` / ``common.doctor_directory`` /
    the ``organizations`` column), so the summary cannot disagree with actual
    server behaviour.  Each effect is stated in plain English and Bangla, and
    names the endpoint that changes the setting.
    """
    config = org.config if isinstance(org.config, dict) else {}
    directory = get_doctor_directory_config(config)
    queue_calling = get_queue_calling_config(config, org.facility_type)
    reception = get_reception_config(config)
    patient_accounts = bool(org.patient_self_service_enabled)
    return [
        {
            "key": "patient_accounts",
            "introduced_by": "VS-08",
            "enabled": patient_accounts,
            "value": {"patient_self_service_enabled": patient_accounts},
            "label": {"en": "Patient self-service accounts",
                      "bn": "রোগীর স্ব-সেবা অ্যাকাউন্ট"},
            "effect": {
                "en": ("When on, patients can sign in to view and book their "
                       "own appointments. When off, patient sign-in is refused "
                       "and staff registration, booking and queue work "
                       "continue unchanged."),
                "bn": ("চালু থাকলে রোগীরা সাইন ইন করে নিজের অ্যাপয়েন্টমেন্ট দেখতে ও "
                       "বুক করতে পারবেন। বন্ধ থাকলে রোগীর সাইন ইন প্রত্যাখ্যাত হবে; "
                       "স্টাফের নিবন্ধন, বুকিং ও কিউ কাজ আগের মতোই চলবে।"),
            },
            "setting_endpoint": f"/api/v1/orgs/{org.id}/patient-accounts-config",
        },
        {
            "key": "doctor_directory_visibility",
            "introduced_by": "VS-06",
            "enabled": bool(directory["branch_directory_enabled"]),
            "value": {"visibility": directory["visibility"],
                      "allowed_modes": directory["allowed_modes"]},
            "label": {"en": "Doctor directory visibility",
                      "bn": "ডাক্তার ডিরেক্টরি দৃশ্যমানতা"},
            "effect": {
                "en": ("Off: a doctor sees only their own profile. On: a "
                       "doctor also sees a read-only list of the doctors "
                       "assigned to their own branch; colleagues' mobile "
                       "numbers stay hidden."),
                "bn": ("বন্ধ থাকলে একজন ডাক্তার কেবল নিজের প্রোফাইল দেখবেন। চালু থাকলে "
                       "নিজের শাখার ডাক্তারদের একটি শুধু-পড়ার তালিকাও দেখবেন; "
                       "সহকর্মীর মোবাইল নম্বর গোপন থাকবে।"),
            },
            "setting_endpoint": f"/api/v1/orgs/{org.id}/doctor-directory-config",
        },
        {
            "key": "doctor_queue_calling",
            "introduced_by": "VS-02",
            "enabled": bool(queue_calling["doctor_queue_calling_enabled"]),
            "value": {
                "doctor_queue_calling_enabled":
                    bool(queue_calling["doctor_queue_calling_enabled"]),
                "default_doctor_queue_calling_enabled":
                    bool(queue_calling["default_doctor_queue_calling_enabled"]),
            },
            "label": {"en": "Doctors call their own queue",
                      "bn": "ডাক্তার নিজেই নিজের কিউ ডাকবেন"},
            "effect": {
                "en": ("When on, a doctor may call their own patients forward "
                       "from the queue. When off, only the front desk may call "
                       "patients forward."),
                "bn": ("চালু থাকলে ডাক্তার নিজের রোগীদের কিউ থেকে সামনে ডাকতে পারবেন। "
                       "বন্ধ থাকলে কেবল ফ্রন্ট ডেস্ক রোগীদের ডাকতে পারবে।"),
            },
            "setting_endpoint": f"/api/v1/orgs/{org.id}/queue-calling-config",
        },
        {
            "key": "reception",
            "introduced_by": "VS-05",
            "enabled": bool(reception["enabled"]),
            "value": {"enabled": bool(reception["enabled"])},
            "label": {"en": "Reception desk", "bn": "রিসেপশন ডেস্ক"},
            "effect": {
                "en": ("When on, receptionists can use their branch's "
                       "registration and appointment capabilities. When off, "
                       "every receptionist capability is refused on the "
                       "server; staff records and history are untouched."),
                "bn": ("চালু থাকলে রিসেপশনিস্টরা নিজের শাখার নিবন্ধন ও অ্যাপয়েন্টমেন্ট "
                       "কাজ করতে পারবেন। বন্ধ থাকলে সার্ভারে রিসেপশনিস্টের সব অনুমতি "
                       "প্রত্যাখ্যাত হবে; স্টাফের তথ্য ও ইতিহাস অপরিবর্তিত থাকবে।"),
            },
            "setting_endpoint": f"/api/v1/orgs/{org.id}/reception-config",
        },
    ]


@router.get("/api/v1/orgs/{org_id}/settings-summary")
def organization_settings_summary(
        org_id: str,
        auth: AuthContext = Depends(require_permission("facility.read"))):
    """Every tenant toggle VS-11 lists, with its plain-language effect.

    Tenant plane only: a platform administrator is refused non-disclosingly and
    must use the consented support path instead.  ``facility.read`` is the same
    capability the sibling settings reads require, so every tenant role that
    can open a settings screen can read the summary.
    """
    _tenant_org(auth, org_id)
    session = SessionFactory()
    try:
        org = _org_or_404(session, org_id)
        toggles = _settings_toggles(org)
        return {
            "organization_id": org.id,
            "organization_name": org.name,
            "facility_type": org.facility_type,
            "toggles": toggles,
            "total": len(toggles),
        }
    finally:
        session.close()

