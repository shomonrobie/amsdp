"""VS-04 — staff, invitations and effective-dated scoped roles with history.

The slice's promise (`P2`, `POB-09`–`POB-12`, `POB-18`, `POB-23`): an Org Admin
invites a receptionist for a branch, schedules her to become a floor assistant
from a stated instant, and can afterwards show exactly who held which role, where,
from when and until when.

Four rules carry that promise, and each is enforced somewhere that cannot be
argued with:

1. **One active operational role per person per organisation** (`POB-09`) is the
   partial unique index ``uq_staff_one_operational_role``.  Creating an
   immediately-effective second role is answered ``409`` from a pre-check *and*
   from ``IntegrityError``, so two concurrent attempts cannot both win.
2. **A change never activates early** (`POB-10`).  State is not derived from the
   clock at read time; :func:`settle_assignments` moves a ``scheduled`` row to
   ``active`` only when its instant has arrived, and is idempotent.  That is what
   makes *t−1s inactive, t active* a statement that can be proved.
3. **History is append-only** (`POB-12`).  Every transition writes a new
   ``staff_role_assignment_history`` row; nothing there is ever updated or
   deleted, so the rows that existed before a change are byte-identical after it.
4. **Scope is server-derived** (`POB-18`).  A branch administrator may invite and
   assign only inside the branch its token carries; another branch is the
   non-disclosing ``404`` an unknown id gets, and is audited.

Invitation *delivery* is deliberately absent (`P5`): until `GATE-MSG` passes,
sending is reported as ``channel_unavailable`` and the token is handed to the
administrator.  A fabricated success would be worse than an explicit failure.
"""

import hashlib
import logging
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from fastapi import APIRouter, Body, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError

from common.audit import record_audit
from common.auth import AuthContext, get_current_user, require_permission
from common.database import SessionFactory
from common.models import (
    Branch, Doctor, FacilityFloor, StaffInvitation, StaffMembership,
    StaffRoleAssignment, StaffRoleAssignmentHistory, StaffUser,
)
from common import role_resolution
from common.permissions import (
    BRANCH_REQUIRED_ROLES, FLOOR_SCOPED_ROLES, PERMISSIONS, can_grant_role,
)
from common.role_resolution import (RoleResolutionError,
                                    resolve_effective_scope)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["staff-admin"])

#: The roles this slice assigns.  ``org_admin``/``super_admin`` are
#: *memberships*, created by onboarding or platform provisioning, never by a role
#: change — assigning them here would be a second path to tenant authority.
OPERATIONAL_ROLES = ("receptionist", "branch_admin", "assistant", "doctor",
                     "floor_assistant", "doctor_assistant")

INVITATION_DAYS = 7
#: One sentence for every "not available" invitation refusal, so an administrator
#: cannot use the route to test whether a username exists in another tenant.
_INVITE_REFUSED = "this invitation cannot be created with the details supplied"


def _now() -> datetime:
    """The one clock settlement and effective-role resolution share.

    Delegates to :func:`common.role_resolution.now_utc` rather than reading its
    own clock, so the instant a settlement is driven with and the instant the
    resolver applies are the same one — a test can pin it once (Product Owner
    correction `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`).
    """
    return role_resolution.now_utc()


def _as_utc(value: Optional[datetime], *, default: datetime) -> datetime:
    """A timezone-aware instant; a naive value is read as UTC, never as local.

    Silently treating a naive ``effective_from`` as the server's local time would
    move a scheduled activation by hours without saying so — the opposite of
    "activates at the stated instant" (`POB-10`).
    """
    if value is None:
        return default
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _token_hash(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _history(session, *, assignment, action: str, actor_id: str,
             effective_to=None, reason: str = "") -> None:
    """Append one history row.  Never called with an update or a delete."""
    session.add(StaffRoleAssignmentHistory(
        id=str(uuid.uuid4()),
        assignment_id=assignment.id,
        staff_user_id=assignment.staff_user_id,
        organization_id=assignment.organization_id,
        branch_id=assignment.branch_id,
        role=assignment.role,
        action=action,
        effective_from=assignment.effective_from,
        effective_to=effective_to,
        actor_id=actor_id,
        reason=reason,
    ))


def settle_assignments(session, *, organization_id: str, staff_user_id: str,
                       now: Optional[datetime] = None, actor_id: str = "system",
                       commit: bool = True) -> int:
    """Activate every scheduled assignment whose instant has arrived.

    Idempotent and safe to call repeatedly: only rows still ``scheduled`` are
    considered.  For each one, the current slot holder (if any) is ended at the
    new row's instant — recorded in the history table — and the new row takes the
    slot.  The partial unique index is the last word if two settlements race: the
    loser gets ``IntegrityError`` and this function rolls back and re-runs once
    against the committed state.

    Returns the number of assignments activated.
    """
    moment = _as_utc(now, default=_now())
    activated = 0
    for attempt in (1, 2):
        try:
            # ``FOR UPDATE`` is what decides a race between this step and a
            # cancellation (VS-04-FU-01): PostgreSQL re-evaluates the
            # ``status = 'scheduled'`` predicate on the row version it finds
            # after the lock is released, so a row cancelled in the meantime is
            # skipped instead of being promoted back to ``active``.
            due = session.query(StaffRoleAssignment).filter(
                StaffRoleAssignment.organization_id == organization_id,
                StaffRoleAssignment.staff_user_id == staff_user_id,
                StaffRoleAssignment.status == "scheduled",
                StaffRoleAssignment.effective_from <= moment,
            ).order_by(StaffRoleAssignment.effective_from).with_for_update().all()
            for row in due:
                holder = session.query(StaffRoleAssignment).filter(
                    StaffRoleAssignment.organization_id == organization_id,
                    StaffRoleAssignment.staff_user_id == staff_user_id,
                    StaffRoleAssignment.occupies_slot.is_(True),
                    StaffRoleAssignment.id != row.id,
                ).first()
                if holder is not None:
                    holder.status = "ended"
                    holder.effective_to = row.effective_from
                    holder.occupies_slot = False
                    holder.superseded_by = row.id
                    _history(session, assignment=holder, action="ended",
                             actor_id=actor_id, effective_to=row.effective_from,
                             reason="superseded by a scheduled change")
                    # Release the slot *before* the next row claims it.  Both
                    # changes are pending in one transaction, and the partial
                    # unique index is evaluated per statement: without this flush
                    # the UPDATE that sets the new row's slot can be sent first,
                    # and the index refuses it as a second holder.
                    session.flush()
                row.status = "active"
                row.occupies_slot = True
                _history(session, assignment=row, action="activated",
                         actor_id=actor_id, reason="effective date reached")
                # The person's own role is what authorisation reads, so it moves
                # with the assignment that takes the slot.  Leaving it behind
                # would let a settled change grant nothing.
                person = session.query(StaffUser).filter(
                    StaffUser.id == staff_user_id).first()
                if person is not None:
                    person.role = row.role
                    person.branch_id = row.branch_id
                activated += 1
            if commit:
                session.commit()
            else:
                session.flush()
            return activated
        except IntegrityError:
            session.rollback()
            if attempt == 2:
                raise
    return activated


def settle_due_assignments(*, now: Optional[datetime] = None, limit: int = 200,
                           session_factory=None) -> dict:
    """One pass of the settlement sweep: every due pair, settled once.

    ``VS-04`` §8.5 named the gap: a scheduled change became *recorded* only when
    a role route happened to run.  This is the selection a background loop makes
    — ``status = 'scheduled' AND effective_from <= now()``, exactly what
    ``idx_staff_assignment_due (status, effective_from)`` indexes — grouped by
    ``(organization_id, staff_user_id)`` and settled through
    :func:`settle_assignments`, the same idempotent step the routes call.

    Guarantees preserved from the routes:

    * **never early** — the filter is ``effective_from <= moment``, not ``<``;
    * **committed state only** — a row inserted after the selection is settled on
      the next pass;
    * **one transaction per person** — a failure is rolled back and counted, and
      the pass continues; one bad row cannot stall the rest;
    * **the index still arbitrates** — a collision with a request settlement is
      the partial unique index's to decide, and the loser re-runs and finds
      nothing due;
    * **a missing table is not an error** — before the `VS-04` migration is
      applied there is nothing to settle.

    Returns ``{"pairs": n, "activated": n, "failures": n}``.
    """
    moment = _as_utc(now, default=_now())
    factory = session_factory or SessionFactory
    probe = factory()
    try:
        if not sa_inspect(probe.get_bind()).has_table("staff_role_assignments"):
            return {"pairs": 0, "activated": 0, "failures": 0}
        rows = probe.query(
            StaffRoleAssignment.organization_id,
            StaffRoleAssignment.staff_user_id,
        ).filter(
            StaffRoleAssignment.status == "scheduled",
            StaffRoleAssignment.effective_from <= moment,
        ).order_by(StaffRoleAssignment.effective_from).limit(
            max(1, int(limit))).all()
    finally:
        probe.close()
    pairs = list(dict.fromkeys((row[0], row[1]) for row in rows))
    activated = failures = 0
    for org_id, staff_user_id in pairs:
        session = factory()
        try:
            activated += settle_assignments(
                session, organization_id=org_id, staff_user_id=staff_user_id,
                now=moment, actor_id="system")
        except Exception:
            session.rollback()
            failures += 1
            # The traceback goes to the log; the pass continues for the rest.
            logger.exception(
                "role settlement failed for one scheduled pair; the pass continues")
        finally:
            session.close()
    return {"pairs": len(pairs), "activated": activated, "failures": failures}


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class InvitationCreate(BaseModel):
    username: str
    display_name: str
    role: str
    branch_id: Optional[str] = None
    #: VS-05: the scope the first assignment will carry for a floor-scoped or
    #: doctor-scoped role (`POB-06`…`POB-08`).
    floor_id: Optional[str] = None
    doctor_id: Optional[str] = None
    mobile: Optional[str] = None
    email: Optional[str] = None
    locale: str = "bn"
    expires_in_days: int = INVITATION_DAYS


class InvitationAccept(BaseModel):
    token: str
    password: str


class AssignmentCreate(BaseModel):
    role: str
    branch_id: Optional[str] = None
    doctor_id: Optional[str] = None
    #: VS-05: required for ``floor_assistant`` and ``doctor_assistant``.
    floor_id: Optional[str] = None
    effective_from: Optional[datetime] = None
    reason: str = ""


class AssignmentCancel(BaseModel):
    """Body of the cancel route — the reason is optional (VS-04-FU-01)."""

    reason: str = ""


def _check_role(auth: AuthContext, role: str) -> None:
    """Validate the role *and* the caller's right to grant it."""
    if role not in OPERATIONAL_ROLES:
        raise HTTPException(
            422, "role must be one of " + ", ".join(OPERATIONAL_ROLES))
    if role not in PERMISSIONS:
        raise HTTPException(422, f"unknown role: {role}")
    if not auth.is_super_admin and not can_grant_role(auth.role, role):
        raise HTTPException(403, "cannot grant a role at or above your own level")


def _branch_for(auth: AuthContext, session, branch_id: Optional[str]) -> Optional[str]:
    """The branch this act may use, or a non-disclosing 404.

    An organization-wide administrator may name any branch of its own tenant (or
    none).  A branch administrator is confined to the branch in its token: naming
    another branch, or naming none at all, is answered exactly like an unknown id.
    """
    if auth.is_organization_wide:
        if branch_id is None:
            return None
        branch = session.query(Branch).filter(
            Branch.id == branch_id,
            Branch.organization_id == auth.organization_id).first()
        if branch is None:
            raise HTTPException(404, "not found")
        return branch.id
    if not auth.branch_id:
        raise HTTPException(404, "not found")
    if branch_id is not None and branch_id != auth.branch_id:
        raise HTTPException(404, "not found")
    branch = session.query(Branch).filter(
        Branch.id == auth.branch_id,
        Branch.organization_id == auth.organization_id).first()
    if branch is None:
        raise HTTPException(404, "not found")
    return branch.id


def _scoped_role_scope(session, auth: AuthContext, *, role: str,
                       branch_id: Optional[str], floor_id: Optional[str],
                       doctor_id: Optional[str]):
    """Resolve and validate the scope *role* requires (VS-05, Architecture §F.4).

    Returns ``(branch_id, floor_id, doctor_id)``.  The rules are the approved
    scope table, enforced server-side before any row is written:

    * ``receptionist``, ``branch_admin``, ``floor_assistant``,
      ``doctor_assistant`` require a **branch** (`POB-05`, `POB-18`);
    * ``floor_assistant`` and ``doctor_assistant`` require a **floor**, and the
      floor must belong to that branch and to the caller's organization — a
      floor in another tenant is the non-disclosing ``404`` an unknown id gets;
    * ``doctor_assistant`` requires the **one doctor** it supports, active in
      the same organization (`POB-07`);
    * a ``floor_assistant``'s scope is branch + floor only: any ``doctor_id``
      is dropped rather than stored as a second, contradictory scope.
    """
    if floor_id:
        floor = session.query(FacilityFloor).filter(
            FacilityFloor.id == floor_id,
            FacilityFloor.organization_id == auth.organization_id).first()
        if floor is None:
            raise HTTPException(404, "not found")
        if branch_id is None:
            branch_id = floor.branch_id
        elif floor.branch_id != branch_id:
            raise HTTPException(422, "floor does not belong to branch")
    if role in BRANCH_REQUIRED_ROLES and not branch_id:
        raise HTTPException(422, f"branch_id is required for role {role}")
    if role in FLOOR_SCOPED_ROLES and not floor_id:
        raise HTTPException(422, f"floor_id is required for role {role}")
    if role == "doctor_assistant":
        if not doctor_id:
            raise HTTPException(
                422, "doctor_id is required for role doctor_assistant")
        doctor = session.query(Doctor).filter(
            Doctor.id == doctor_id,
            Doctor.organization_id == auth.organization_id,
            Doctor.status == "active").first()
        if doctor is None:
            raise HTTPException(
                422, f"doctor_id {doctor_id} must reference an active doctor "
                     f"in the same organization")
    if role == "floor_assistant":
        doctor_id = None
    return branch_id, floor_id, doctor_id


# ---------------------------------------------------------------------------
# Invitations
# ---------------------------------------------------------------------------

@router.post("/api/v1/staff/invitations", status_code=202)
def create_invitation(
    data: InvitationCreate,
    auth: AuthContext = Depends(require_permission("staff.manage")),
):
    """Record an invitation and report the delivery honestly.

    `P5` is explicit: until `GATE-MSG` passes, invitation *sending* must surface
    an explicit "channel unavailable" outcome, never a fabricated success.  This
    route commits the invitation and answers **202** with
    ``delivery: "channel_unavailable"`` — the invitation is real, the delivery did
    not happen, and the one-time token is returned exactly once so an
    administrator can hand it over.  The token is stored only as a SHA-256 hash.

    `POB-23`: mobile is optional.  Nothing here requires a phone number, and
    nothing invents a verification step the platform cannot perform.
    """
    _check_role(auth, data.role)
    username = (data.username or "").strip()
    if len(username) < 3 or len(username) > 60:
        raise HTTPException(422, "username must be 3-60 characters")
    if not (data.display_name or "").strip():
        raise HTTPException(422, "display_name is required")

    session = SessionFactory()
    try:
        branch_id = _branch_for(auth, session, data.branch_id)
        # VS-05: branch / floor / doctor scope required by the role is resolved
        # and validated here (Architecture §F.4) — a missing or foreign scope is
        # refused before the invitation row exists.
        branch_id, floor_id, doctor_id = _scoped_role_scope(
            session, auth, role=data.role, branch_id=branch_id,
            floor_id=data.floor_id, doctor_id=data.doctor_id)
        # staff_users.username is unique platform-wide.  A collision is refused
        # with a sentence that does not say *where* the name exists, so an
        # administrator cannot probe another tenant (`.clinerules` §3).
        taken = session.query(StaffUser.id).filter(
            func.lower(StaffUser.username) == username.lower()).first()
        if taken:
            raise HTTPException(409, _INVITE_REFUSED)

        raw = secrets.token_urlsafe(32)
        days = max(1, min(int(data.expires_in_days or INVITATION_DAYS), 30))
        invitation = StaffInvitation(
            id=str(uuid.uuid4()),
            organization_id=auth.organization_id,
            branch_id=branch_id,
            username=username,
            display_name=data.display_name.strip(),
            role=data.role,
            floor_id=floor_id,
            doctor_id=doctor_id,
            mobile=(data.mobile or "").strip() or None,
            email=(data.email or "").strip() or None,
            locale=(data.locale or "bn"),
            token_hash=_token_hash(raw),
            status="pending",
            invited_by=auth.user_id,
            expires_at=_now() + timedelta(days=days),
            delivery_status="channel_unavailable",
        )
        session.add(invitation)
        session.flush()
        record_audit(
            session, service="identity", org_id=auth.organization_id,
            action="staff.invited", target_type="staff_invitation",
            target_id=invitation.id, actor_id=auth.user_id,
            actor_role=auth.role, branch_id=branch_id or "",
            after={"username": invitation.username, "role": invitation.role,
                   "branch_id": branch_id, "floor_id": floor_id,
                   "doctor_id": doctor_id,
                   "delivery_status": "channel_unavailable"},
            reason="invitation recorded; no messaging channel is configured",
        )
        session.commit()
        return {
            "invitation_id": invitation.id,
            "username": invitation.username,
            "role": invitation.role,
            "branch_id": branch_id,
            "floor_id": floor_id,
            "doctor_id": doctor_id,
            "expires_at": invitation.expires_at.isoformat(),
            "delivery": "channel_unavailable",
            "detail": (
                "no messaging channel is configured, so nothing was sent. The "
                "invitation is recorded; deliver the token below by hand. It is "
                "shown once and is not stored."
            ),
            "invitation_token": raw,
        }
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, _INVITE_REFUSED)
    finally:
        session.close()


@router.post("/api/v1/staff/invitations/accept", status_code=201)
def accept_invitation(data: InvitationAccept):
    """Redeem a one-time token: create the staff user, membership and first role.

    Public, because the invited person has no principal yet — the token *is* the
    credential.  Single use is enforced by a row lock: the path locks the
    invitation row, re-checks ``status`` under the lock and only then writes, so a
    second or concurrent acceptance is a ``409`` and never a second account.  An
    unknown token and an expired one are different answers on purpose: the holder
    of the token is the person it was issued to, so "expired" tells them to ask
    for a new one and discloses nothing about anybody else.
    """
    if len(data.password or "") < 8:
        raise HTTPException(422, "password must be at least 8 characters")
    session = SessionFactory()
    try:
        invitation = session.query(StaffInvitation).filter(
            StaffInvitation.token_hash == _token_hash((data.token or "").strip())
        ).with_for_update().first()
        if invitation is None:
            raise HTTPException(404, "not found")
        if invitation.status != "pending":
            raise HTTPException(409, "this invitation is no longer valid")
        if _as_utc(invitation.expires_at, default=_now()) <= _now():
            invitation.status = "expired"
            session.commit()
            raise HTTPException(409, "this invitation has expired")

        user = StaffUser(
            id=str(uuid.uuid4()),
            organization_id=invitation.organization_id,
            branch_id=invitation.branch_id,
            username=invitation.username,
            password_hash=bcrypt.hashpw(
                data.password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8"),
            display_name=invitation.display_name,
            role=invitation.role,
            # VS-05: the legacy single doctor field mirrors the invitation's
            # scope for a doctor-scoped role (none for every other role).
            doctor_id=invitation.doctor_id,
            email=invitation.email,
            mobile=invitation.mobile,
            locale=invitation.locale or "bn",
            status="active",
        )
        session.add(user)
        session.flush()
        session.add(StaffMembership(
            id=str(uuid.uuid4()),
            staff_user_id=user.id,
            organization_id=invitation.organization_id,
            branch_id=invitation.branch_id,
            role=invitation.role,
            managed=False,
            status="active",
        ))
        moment = _now()
        assignment = StaffRoleAssignment(
            id=str(uuid.uuid4()),
            staff_user_id=user.id,
            organization_id=invitation.organization_id,
            branch_id=invitation.branch_id,
            scope_type=("doctor" if invitation.doctor_id
                        else "floor" if invitation.floor_id
                        else "branch" if invitation.branch_id
                        else "organization"),
            doctor_id=invitation.doctor_id,
            floor_id=invitation.floor_id,
            role=invitation.role,
            effective_from=moment,
            status="active",
            occupies_slot=True,
            created_by=invitation.invited_by,
            reason="accepted invitation",
        )
        session.add(assignment)
        session.flush()
        _history(session, assignment=assignment, action="created",
                 actor_id=invitation.invited_by or "invitation")
        _history(session, assignment=assignment, action="activated",
                 actor_id="invitation",
                 reason="accepted and effective immediately")

        invitation.status = "accepted"
        invitation.accepted_at = moment
        invitation.accepted_staff_user_id = user.id
        record_audit(
            session, service="identity", org_id=invitation.organization_id,
            action="staff.invitation_accepted", target_type="staff_user",
            target_id=user.id, actor_id=user.id, actor_role=user.role,
            branch_id=user.branch_id or "",
            after={"username": user.username, "role": user.role,
                   "invitation_id": invitation.id},
            reason="one-time invitation token redeemed",
        )
        session.commit()
        return {
            "user_id": user.id,
            "organization_id": user.organization_id,
            "branch_id": user.branch_id,
            "role": user.role,
            "floor_id": assignment.floor_id,
            "doctor_id": assignment.doctor_id,
            "assignment_id": assignment.id,
        }
    except HTTPException:
        raise
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, _INVITE_REFUSED)
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Effective-dated role assignments
# ---------------------------------------------------------------------------

def _assignment_dict(row) -> dict:
    return {
        "id": row.id,
        "staff_user_id": row.staff_user_id,
        "role": row.role,
        "branch_id": row.branch_id,
        "scope_type": row.scope_type,
        "doctor_id": row.doctor_id,
        "floor_id": row.floor_id,
        "effective_from": row.effective_from.isoformat() if row.effective_from else None,
        "effective_to": row.effective_to.isoformat() if row.effective_to else None,
        "status": row.status,
        "superseded_by": row.superseded_by,
        "reason": row.reason,
    }


def _history_dict(row) -> dict:
    return {
        "id": row.id,
        "assignment_id": row.assignment_id,
        "role": row.role,
        "action": row.action,
        "effective_from": row.effective_from.isoformat() if row.effective_from else None,
        "effective_to": row.effective_to.isoformat() if row.effective_to else None,
        "actor_id": row.actor_id,
        "reason": row.reason,
        "recorded_at": row.recorded_at.isoformat() if row.recorded_at else None,
    }


def _managed_user(session, auth: AuthContext, user_id: str):
    """The staff row this caller may administer, or the non-disclosing 404.

    Cross-tenant and cross-branch are the same answer an unknown id gets, and the
    check runs before anything about the row is returned — a colleague's existence
    is not a fact the caller may learn from the shape of the refusal.
    """
    user = session.query(StaffUser).filter(StaffUser.id == user_id).first()
    if user is None or user.organization_id != auth.organization_id:
        raise HTTPException(404, "not found")
    if not auth.is_organization_wide:
        if not auth.branch_id or user.branch_id != auth.branch_id:
            raise HTTPException(404, "not found")
    return user


@router.get("/api/v1/staff/users/{user_id}/role-assignments")
def list_role_assignments(
    user_id: str,
    auth: AuthContext = Depends(require_permission("staff.read")),
):
    """The person's assignments and the append-only history behind them.

    Settles first, so a scheduled change whose instant has arrived is reported as
    ``active`` and the superseded row as ``ended`` — a read that skipped the step
    would report the old role as current and quietly disagree with the database.
    An unknown id, another tenant's staff member and a colleague in another branch
    are all ``404``.

    ``effective_role`` / ``effective_branch_id`` are computed by the **same**
    resolver the authorisation boundary uses (VS-04-FU-01, `O-VS04FU01-5`), so
    the screen cannot show a role the server would not enforce.  When the
    history exists but no interval applies, they are ``null`` — the screen is
    shown an unresolved answer rather than the stale staff record.
    """
    session = SessionFactory()
    try:
        user = _managed_user(session, auth, user_id)
        settle_assignments(session, organization_id=user.organization_id,
                           staff_user_id=user.id, actor_id=auth.user_id)
        assignments = session.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == user.id,
        ).order_by(StaffRoleAssignment.effective_from).all()
        history = session.query(StaffRoleAssignmentHistory).filter(
            StaffRoleAssignmentHistory.staff_user_id == user.id,
        ).order_by(StaffRoleAssignmentHistory.recorded_at).all()
        try:
            effective_role, effective_branch_id, effective_floor_id = (
                None, None, None)
            scope = resolve_effective_scope(
                session, staff_user_id=user.id,
                organization_id=user.organization_id,
                fallback_role=user.role,
                fallback_branch_id=user.branch_id)
            effective_role = scope.role
            effective_branch_id = scope.branch_id
            effective_floor_id = scope.floor_id
        except RoleResolutionError:
            effective_role, effective_branch_id, effective_floor_id = (
                None, None, None)
        return {
            "user_id": user.id,
            "effective_role": effective_role,
            "effective_branch_id": effective_branch_id,
            "effective_floor_id": effective_floor_id,
            "assignments": [_assignment_dict(row) for row in assignments],
            "history": [_history_dict(row) for row in history],
        }
    finally:
        session.close()


@router.post("/api/v1/staff/users/{user_id}/role-assignments", status_code=201)
def create_role_assignment(
    user_id: str,
    data: AssignmentCreate,
    auth: AuthContext = Depends(require_permission("staff.manage")),
):
    """Schedule a role change, or make one effective now.

    * ``effective_from`` in the future → a ``scheduled`` row; nothing changes yet,
      and the person keeps the role they hold (`POB-10`: never early).
    * ``effective_from`` now or in the past → the row becomes ``active`` and takes
      the slot.  If anybody already holds the slot, the attempt is a ``409`` from a
      pre-check **and** from ``uq_staff_one_operational_role`` — that second half
      is what makes two concurrent attempts deterministic rather than lucky
      (`POB-09`).
    * The person's own ``staff_users.role`` / ``branch_id`` move with the
      assignment that takes the slot, because that is what authorisation reads.
    """
    _check_role(auth, data.role)
    session = SessionFactory()
    try:
        user = _managed_user(session, auth, user_id)
        branch_id = _branch_for(auth, session, data.branch_id)
        # VS-05: the scope the role requires (branch / floor / doctor) is
        # validated before anything is written.  A floor assistant or doctor
        # assistant row can therefore never carry a partial scope.
        branch_id, floor_id, doctor_id = _scoped_role_scope(
            session, auth, role=data.role, branch_id=branch_id,
            floor_id=data.floor_id, doctor_id=data.doctor_id)
        moment = _now()
        start = _as_utc(data.effective_from, default=moment)
        settle_assignments(session, organization_id=user.organization_id,
                           staff_user_id=user.id, actor_id=auth.user_id)
        immediate = start <= moment

        assignment = StaffRoleAssignment(
            id=str(uuid.uuid4()),
            staff_user_id=user.id,
            organization_id=user.organization_id,
            branch_id=branch_id,
            scope_type=("doctor" if doctor_id
                        else "floor" if floor_id
                        else "branch" if branch_id else "organization"),
            doctor_id=doctor_id,
            floor_id=floor_id,
            role=data.role,
            effective_from=start,
            status="scheduled",
            occupies_slot=False,
            created_by=auth.user_id,
            reason=(data.reason or "")[:200],
        )
        if immediate:
            holder = session.query(StaffRoleAssignment).filter(
                StaffRoleAssignment.organization_id == user.organization_id,
                StaffRoleAssignment.staff_user_id == user.id,
                StaffRoleAssignment.occupies_slot.is_(True),
            ).first()
            if holder is not None:
                raise HTTPException(
                    409,
                    "an active operational role already exists for this person; "
                    "schedule the change for a future instant")
            assignment.status = "active"
            assignment.occupies_slot = True
            user.role = data.role
            user.branch_id = branch_id

        session.add(assignment)
        session.flush()
        _history(session, assignment=assignment, action="created",
                 actor_id=auth.user_id, reason=assignment.reason)
        if immediate:
            _history(session, assignment=assignment, action="activated",
                     actor_id=auth.user_id, reason="effective immediately")
        record_audit(
            session, service="identity", org_id=user.organization_id,
            action="staff.role_assigned", target_type="staff_user",
            target_id=user.id, actor_id=auth.user_id, actor_role=auth.role,
            branch_id=branch_id or "",
            after={"assignment_id": assignment.id, "role": data.role,
                   "branch_id": branch_id, "floor_id": floor_id,
                   "doctor_id": doctor_id, "status": assignment.status,
                   "effective_from": start.isoformat()},
            reason=assignment.reason,
        )
        session.commit()
        return _assignment_dict(assignment)
    except HTTPException:
        raise
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            409,
            "an active operational role already exists for this person; "
            "schedule the change for a future instant")
    finally:
        session.close()


@router.post(
    "/api/v1/staff/users/{user_id}/role-assignments/{assignment_id}/cancel")
def cancel_role_assignment(
    user_id: str,
    assignment_id: str,
    data: Optional[AssignmentCancel] = Body(default=None),
    auth: AuthContext = Depends(require_permission("staff.manage")),
):
    """Withdraw a **scheduled** assignment (VS-04-FU-01).

    Matching the verb-shaped precedent ``POST /api/v1/appointments/{id}/cancel``.
    Only a ``scheduled`` row may be cancelled: an ``active`` role ends when a
    scheduled successor takes the slot, never by an early cancellation
    (`O-VS04FU01-6`), and a row that has already ended or been cancelled is
    answered ``409`` like any other non-``scheduled`` row.

    Isolation, in order:

    1. ``staff.manage`` gates the route before any row is loaded (``403``).
    2. ``_managed_user`` decides the tenant and branch boundary: another tenant,
       another branch for a branch-scoped caller, or an unknown person is the
       non-disclosing ``404`` — and the denial middleware records it.
    3. The assignment is looked up **inside** that scope: it must belong to that
       person *and* that organisation.  An assignment id belonging to somebody
       else is the same ``404`` — no existence oracle.
    4. The row is read ``FOR UPDATE`` and its ``status`` re-checked inside the
       transaction, so a race with the settlement sweep is decided by the row
       itself: the loser is ``409`` and writes no history and no audit row.

    The cancellation is recorded as a new ``cancelled`` history row (actor and
    optional reason; nothing earlier is rewritten or deleted) and as one
    ``staff.role_assignment_cancelled`` audit event.  A cancelled schedule never
    activates — :func:`settle_assignments` selects only ``scheduled`` rows.
    """
    session = SessionFactory()
    try:
        user = _managed_user(session, auth, user_id)
        row = session.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.id == assignment_id,
            StaffRoleAssignment.staff_user_id == user.id,
            StaffRoleAssignment.organization_id == user.organization_id,
        ).with_for_update().first()
        if row is None:
            raise HTTPException(404, "not found")
        if row.status != "scheduled":
            raise HTTPException(
                409, "only a scheduled assignment can be cancelled")
        previous_status = row.status
        row.status = "cancelled"
        # A cancelled schedule must never hold the slot the partial unique index
        # defends.  (A scheduled row already has occupies_slot False; this keeps
        # the invariant true even for a row written by hand.)
        row.occupies_slot = False
        reason = ((data.reason if data is not None else "") or "")[:200]
        session.flush()
        _history(session, assignment=row, action="cancelled",
                 actor_id=auth.user_id, reason=reason)
        record_audit(
            session, service="identity", org_id=user.organization_id,
            action="staff.role_assignment_cancelled", target_type="staff_user",
            target_id=user.id, actor_id=auth.user_id, actor_role=auth.role,
            branch_id=row.branch_id or "",
            before={"assignment_id": row.id, "status": previous_status,
                    "role": row.role,
                    "effective_from": (row.effective_from.isoformat()
                                       if row.effective_from else None)},
            after={"assignment_id": row.id, "status": "cancelled",
                   "role": row.role},
            reason=reason,
        )
        session.commit()
        return _assignment_dict(row)
    except HTTPException:
        raise
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            409, "only a scheduled assignment can be cancelled")
    finally:
        session.close()


@router.get("/api/v1/staff/me/context")
def my_context(auth: AuthContext = Depends(get_current_user)):
    """Which organisation this session acts in, and which others exist.

    `POB-16`: a person in two organisations must be shown the active one
    explicitly.  The token's organisation answers "where am I acting"; every other
    live membership is listed beside it with the rule stated — acting there needs
    that organisation's own token, which the sign-in path issues.  This grants
    nothing: the boundary is enforced by ``require_org_access`` on the routes that
    act, and this read only makes it visible.
    """
    session = SessionFactory()
    try:
        rows = session.query(StaffMembership).filter(
            StaffMembership.staff_user_id == auth.user_id,
            StaffMembership.withdrawn_at.is_(None),
        ).all()
        memberships = [
            {"organization_id": row.organization_id, "role": row.role,
             "branch_id": row.branch_id, "status": row.status,
             "active": row.organization_id == auth.organization_id}
            for row in rows
        ]
        return {
            "active_organization_id": auth.organization_id,
            "active_role": auth.role,
            "active_branch_id": auth.branch_id,
            "memberships": memberships,
            "other_memberships": [row for row in memberships if not row["active"]],
            "note": ("your session acts in the active organisation only; sign in "
                     "to another organisation to act there"),
        }
    finally:
        session.close()
