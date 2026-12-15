"""AMSDP Shared Security — Authentication, RBAC, tenant/branch isolation.

FastAPI dependencies for endpoint protection.

Platform administration (owner decision Q-1, 2026-11-12)
-------------------------------------------------------
The platform administrator is no longer a hard-coded bypass.  Its authority is
expressed as two capabilities in ``common.permissions`` — ``platform.admin`` and
``platform.cross_org`` — and every shared decision point below resolves through
them:

* :attr:`AuthContext.is_super_admin` derives from ``platform.admin`` instead of
  comparing the role string, so the role checks already spread across the
  services can no longer outrun the matrix.
* :func:`require_org_access` / :func:`require_branch_access` allow a caller
  outside its own tenant **only** when it holds ``platform.cross_org``, and each
  such access is recorded in the audit trail (:func:`record_platform_access`).
"""

import logging
import os
from typing import Optional

import sqlalchemy as sa
from fastapi import HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

from .audit import record_audit
from .branch_scope import branch_permitted
from .database import SessionFactory
from .models import Branch, Organization, StaffUser
from .permissions import DOCTOR_SCOPED_ROLES
from .role_resolution import (SOURCE_ASSIGNMENT, RoleResolutionError,
                              resolve_effective_scope)

logger = logging.getLogger(__name__)

# PO-RBAC-01: load active doctor assignments, resilient to missing table
# (before the f8a1b2c3d4e5 migration is applied).
#
# Return contract:
#   - None: the ``staff_doctor_assignments`` table does not exist yet
#     (pre-migration).  Callers may fall back to legacy ``StaffUser.doctor_id``.
#   - list[str]: the table exists; may be an empty list meaning "no active
#     assignments".  Callers must NOT fall back to legacy ``doctor_id``.
def _load_assigned_doctor_ids(session, staff_user_id: str) -> Optional[list[str]]:
    """Return active doctor assignment IDs for a staff member.

    Returns None if the assignment table does not yet exist (pre-migration),
    signalling that callers may fall back to legacy ``StaffUser.doctor_id``.

    Returns an empty list if the table exists but the staff member has no
    active assignments.  In that case callers must NOT fall back to legacy
    ``doctor_id`` — an explicit revocation must remain effective.

    If the table exists but the query fails, the exception propagates so the
    caller fails closed rather than silently falling back to legacy
    ``StaffUser.doctor_id`` (which could restore access after revocation).
    """
    from sqlalchemy import inspect as sa_inspect
    if not sa_inspect(session.get_bind()).has_table("staff_doctor_assignments"):
        return None
    rows = session.execute(
        sa.text("""
            SELECT doctor_id FROM staff_doctor_assignments
            WHERE staff_user_id = :uid AND status = 'active'
        """), {"uid": staff_user_id}
    ).scalars().all()
    return list(rows)


def _load_capability_grants(session, staff_user_id: str) -> list[dict]:
    """Active staff-level capability grants for *staff_user_id* (Q1/Q4).

    Returns ``[{"capability": str, "branch_id": str|None}, …]``.  A missing
    table (pre-migration) yields an empty list — no grant, therefore exactly the
    role's authority, which is the fail-closed answer.

    A ``branch_id`` of ``None`` means the grant applies to every branch of the
    caller's organization; a named branch limits it to that branch.
    """
    from sqlalchemy import inspect as sa_inspect
    if not sa_inspect(session.get_bind()).has_table("staff_capability_grants"):
        return []
    rows = session.execute(
        sa.text("""
            SELECT capability, branch_id FROM staff_capability_grants
            WHERE staff_user_id = :uid AND status = 'active'
        """), {"uid": staff_user_id}
    ).all()
    return [{"capability": row[0], "branch_id": row[1]} for row in rows]


#: The claim a **switched** session carries (VS-04-FU-01, option C1).  Only
#: ``POST /api/v1/staff/session/branch`` sets it.  Its presence says: "the
#: ``branch`` claim is a branch this session chose", and it is honoured only
#: while that branch is still inside the caller's current permitted set.
SWITCHED_BRANCH_CLAIM = "switched_branch"


def is_organization_wide_role(role: str) -> bool:
    """Is *role* organization-wide — the one definition several readers use.

    ``POB-32`` introduced :attr:`AuthContext.is_organization_wide`; `VS-04-FU-01`
    needs the same answer **before** an ``AuthContext`` exists, because the
    effective role must be resolved from the database first.  One definition,
    two readers, so the two can never disagree.
    """
    from .permissions import check as perm_check
    return (role == "org_admin"
            or perm_check(PLATFORM_ADMIN, role)
            or perm_check(PLATFORM_CROSS_ORG, role))


def _session_branch(session, *, payload: dict, role: str, organization_id: str,
                    resolved_branch, assigned) -> Optional[str]:
    """The branch this request acts in.

    * No switched-session claim → the **effective assignment's** branch (the
      staff record's when the pair has no rows).  The token's ``branch`` claim is
      advisory, exactly as its ``role`` claim is: a scheduled branch move takes
      effect at its stated instant for a session already signed in, and a plain
      login token whose claim is stale can never drag the session back.
    * A switched-session claim → the chosen branch, honoured only while it is
      still inside the caller's current permitted set, re-validated here on
      **every** request.  DR-WORK-03's branch picker (a doctor choosing one of
      their assigned branches for the session) is this case; deactivating the
      doctor's assignment for that branch ends the switched session on the very
      next call instead of at token expiry.  A non-doctor's permitted set is the
      single branch they hold, so a switched claim to any other branch is
      refused — Q-3 is unanswered and nothing here smuggles it in.

    A claim that is no longer permitted is a **403**, not a 404: the answer is
    about the caller's own session, not about another tenant's identifier, so
    there is nothing to disclose and nothing to hide.
    """
    if not payload.get(SWITCHED_BRANCH_CLAIM):
        return resolved_branch
    claim = payload.get("branch")
    if not claim or claim == resolved_branch:
        return resolved_branch
    if not branch_permitted(
            session, claim,
            organization_id=organization_id,
            role=role,
            staff_branch_id=resolved_branch,
            doctor_ids=list(assigned or []),
            organization_wide=is_organization_wide_role(role)):
        raise HTTPException(403, "branch not permitted")
    return claim


def _floor_doctor_ids(session, *, organization_id: str, branch_id: Optional[str],
                      floor_id: Optional[str]) -> list[str]:
    """VS-05 (`POB-06`): the doctors operating on one floor of one branch.

    A ``floor_assistant``'s doctor scope is exactly this set — the doctors with
    an active ``schedule_sessions`` row on that floor at that branch, inside
    the caller's own organisation.  Empty when the floor, the branch or the
    table is missing: the caller fails closed rather than reading the floor
    above it or the whole branch.
    """
    from sqlalchemy import inspect as sa_inspect
    if not organization_id or not branch_id or not floor_id:
        return []
    if not sa_inspect(session.get_bind()).has_table("schedule_sessions"):
        return []
    rows = session.execute(
        sa.text("""
            SELECT DISTINCT doctor_id FROM schedule_sessions
            WHERE organization_id = :org AND branch_id = :branch
              AND floor_id = :floor AND status = 'active'
        """),
        {"org": organization_id, "branch": branch_id, "floor": floor_id},
    ).scalars().all()
    return list(rows)


def _reception_enabled(session, organization_id: str) -> bool:
    """VS-05 (`POB-05`): whether receptionist capabilities are in force here.

    Read from ``organizations.config["reception"]``; a missing or malformed
    block resolves to **enabled** (``common.config.reception_enabled``).
    """
    from .config import reception_enabled
    org = session.query(Organization).filter(
        Organization.id == organization_id).first()
    return reception_enabled(org.config if org is not None else None)


def _resolve_principal(session, user, payload: dict):
    """The principal's effective role, scope, and the per-request loads.

    ``VS-04-FU-01`` option C, with the Product Owner's C1 answer: the role and
    the branch come from ``staff_role_assignments`` for
    ``(staff_user_id, organization_id = token org)``, decided by
    :mod:`common.role_resolution`, **on every request**.  The token's ``role``
    claim is advisory; the database row decides.

    One function used by both :func:`get_current_user` and
    :func:`get_optional_user`, so the two dependencies cannot disagree about
    the same person (the reasoning that produced ``is_organization_wide``).

    VS-05 adds the operational scope fields (`POB-06`…`POB-08`, Architecture
    V1.3.3 §F.4):

    * ``floor_id`` — the effective assignment's floor (``None`` when it carries
      none);
    * ``floor_assistant`` — ``assigned_doctor_ids`` is the set of doctors with
      an active session on that floor at that branch; no floor, no doctors,
      nothing readable;
    * ``doctor_assistant`` — ``assigned_doctor_ids`` is the assignment's one
      doctor (falling back to ``staff_doctor_assignments`` only on the
      no-history path); empty fails closed;
    * ``reception_enabled`` — ``POB-05``: false when the organisation has
      disabled reception, and :meth:`AuthContext.has_capability` then refuses
      every receptionist capability.

    Returns ``(role, branch_id, assigned_doctor_ids, capability_grants,
    floor_id, reception_enabled)``.  Raises ``HTTPException(403)`` when the
    role cannot be resolved or a switched branch is no longer permitted —
    never a wider claim.
    """
    organization_id = payload.get("org")
    # PO-RBAC-01: explicit doctor assignments, loaded per request.
    assigned = _load_assigned_doctor_ids(session, user.id)
    # Fall back to the legacy single doctor_id only when the table does not
    # exist yet (pre-migration).  When the table exists but no active rows
    # are found (assigned == []), legacy doctor_id must NOT be used — an
    # explicit revocation must remain effective.
    if assigned is None and user.doctor_id:
        assigned = [user.doctor_id]
    # AMSDP-APPT-OWNER-DECISIONS-01: explicit capability grants (Q1/Q4).
    grants = _load_capability_grants(session, user.id)
    try:
        scope = resolve_effective_scope(
            session, staff_user_id=user.id, organization_id=organization_id,
            fallback_role=user.role, fallback_branch_id=user.branch_id)
    except RoleResolutionError:
        # Fail closed: history exists but no interval applies.  Never fall back
        # to the staff record's stale role, and never to the token's claim.
        logger.warning("effective role could not be resolved; request refused")
        raise HTTPException(403, "role could not be resolved")
    role, resolved_branch = scope.role, scope.branch_id
    floor_id = scope.floor_id
    branch = _session_branch(
        session, payload=payload, role=role, organization_id=organization_id,
        resolved_branch=resolved_branch, assigned=assigned)
    if role == "floor_assistant":
        # Branch + floor decide the doctor set, never the role name alone.
        assigned = _floor_doctor_ids(
            session, organization_id=organization_id,
            branch_id=resolved_branch, floor_id=floor_id)
    elif role == "doctor_assistant":
        # The assignment names the one doctor this tenure supports; when the
        # tenure came from a row that carries one, it is the only answer.  On
        # the no-history path the loaded staff_doctor_assignments list stands
        # (empty fails closed).
        if scope.source == SOURCE_ASSIGNMENT and scope.doctor_id:
            assigned = [scope.doctor_id]
    reception_enabled = True
    if role == "receptionist":
        reception_enabled = _reception_enabled(session, organization_id)
    return role, branch, assigned, grants, floor_id, reception_enabled



# PO-RBAC-04: protect the last active Organization Admin.
def count_active_org_admins(session, organization_id: str,
                            exclude_user_id: Optional[str] = None) -> int:
    """Return the number of active org_admin users in *organization_id*.

    Optionally excludes *exclude_user_id* (the user being modified).  Used to
    enforce the invariant that every active organization retains at least one
    active org_admin.
    """
    q = session.query(StaffUser).filter(
        StaffUser.organization_id == organization_id,
        StaffUser.role == "org_admin",
        StaffUser.status == "active",
    )
    if exclude_user_id:
        q = q.filter(StaffUser.id != exclude_user_id)
    return q.count()

#: Capability names reserved for platform administration (``common.permissions``).
PLATFORM_ADMIN = "platform.admin"
PLATFORM_CROSS_ORG = "platform.cross_org"


# ---------------------------------------------------------------------------
# JWT configuration
# ---------------------------------------------------------------------------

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


def decode_token(token: str) -> dict:
    """Decode and validate a JWT.  Raises HTTPException on failure."""
    try:
        return jwt.decode(token, _SECRET, algorithms=[_ALGO])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "token expired")
    except jwt.PyJWTError:
        raise HTTPException(401, "invalid token")


bearer_scheme = HTTPBearer(auto_error=False)


# ---------------------------------------------------------------------------
# Authenticated request context
# ---------------------------------------------------------------------------

class AuthContext:
    """Injected into endpoint functions that require authentication."""

    def __init__(self, user_id: str, organization_id: str,
                 branch_id: Optional[str], role: str, username: str,
                 locale: str, status: str, token_payload: dict,
                 doctor_id: Optional[str] = None,
                 assigned_doctor_ids: Optional[list[str]] = None,
                 capability_grants: Optional[list[dict]] = None,
                 floor_id: Optional[str] = None,
                 reception_enabled: bool = True):
        self.user_id = user_id
        self.organization_id = organization_id
        self.branch_id = branch_id
        self.role = role
        self.username = username
        self.locale = locale
        self.status = status
        self.token_payload = token_payload
        self.doctor_id = doctor_id
        # VS-05 (`POB-06`…`POB-08`): the floor the effective assignment is
        # confined to (None when it carries none), and whether the
        # organisation has reception in force (`POB-05`).
        self.floor_id = floor_id
        self.reception_enabled = bool(reception_enabled)
        # AMSDP-APPT-OWNER-DECISIONS-01 (Q1/Q4): explicit capability grants held
        # by this staff member, loaded per request so a revocation takes effect
        # on the very next call.  Empty for every caller without a grant.
        self.capability_grants = list(capability_grants or [])
        # PO-RBAC-01: explicit doctor assignments for this staff member.
        # ``doctor_id`` (legacy single assignment) remains for compatibility;
        # ``assigned_doctor_ids`` is the authoritative list for assistant/doctor
        # role access checks.  Defaults to [doctor_id] when set so existing
        # single-assignment behavior is preserved without a DB lookup.
        if assigned_doctor_ids is not None:
            self.assigned_doctor_ids = list(assigned_doctor_ids)
        elif doctor_id:
            self.assigned_doctor_ids = [doctor_id]
        else:
            self.assigned_doctor_ids = []

    def can_access_doctor(self, doctor_id: Optional[str]) -> bool:
        """Check if the authenticated user may access resources for *doctor_id*.

        BR §8 rule 5: enforce branch and doctor assignment scopes in addition
        to role permissions.  BR §7.4/§7.5: a doctor may access only their own
        operational records; an assistant may operate only for their assigned
        doctor(s).

        PO-RBAC-01: doctor access for assistant/doctor roles is based on the
        explicit ``assigned_doctor_ids`` list (loaded from
        ``staff_doctor_assignments`` at auth time).  The legacy ``doctor_id``
        column remains as a compatibility fallback.  A missing assignment
        (empty list on the token) must fail closed — it must not grant
        unrestricted doctor access.  For all other roles, no doctor
        restriction applies.
        """
        if self.role in DOCTOR_SCOPED_ROLES:
            if not self.assigned_doctor_ids:
                return False
            return doctor_id in self.assigned_doctor_ids
        return True

    def doctor_scope(self) -> Optional[list[str]]:
        """The doctor ids this caller's reads must be confined to, or ``None``.

        BR §7.4 ("a doctor may view their own appointments/queue and schedule")
        and BR §7.5 ("an assistant may … for assigned doctor(s)") are *scopes*,
        not capabilities: holding ``appointment.read`` says which kind of record a
        role may read, and this says which rows.  BR §8.5 therefore requires the
        assignment scope to be enforced **in addition to** the role permission,
        on reads as much as on writes.

        Return contract (the same three-state shape
        :meth:`can_access_doctor` relies on):

        * ``None`` — no doctor confinement applies (every non-clinical role);
        * ``[]`` — the caller is a doctor/assistant with **no** active assignment.
          Callers must fail closed: an unassigned doctor reads nothing, rather
          than falling back to the whole organization;
        * ``[ids…]`` — confine every read to these doctors.

        Reads must never *widen* from this: a request-supplied ``doctor_id`` can
        only narrow the list, and one outside it is a non-disclosing 404.
        """
        if self.role in DOCTOR_SCOPED_ROLES:
            return list(self.assigned_doctor_ids or [])
        return None

    def may_read_doctor(self, doctor_id: Optional[str]) -> bool:
        """True if a single record belonging to *doctor_id* is inside scope.

        The single-record form of :meth:`doctor_scope`, for the routes that load
        one row by id: a row outside the caller's doctor scope is answered exactly
        like one that does not exist (``.clinerules`` §3 — non-disclosing 404).
        """
        scope = self.doctor_scope()
        return scope is None or (doctor_id is not None and doctor_id in scope)

    def has_capability(self, capability: str, branch_id: Optional[str] = None) -> bool:
        """Does this caller hold *capability* — by role or by explicit grant?

        Owner decisions Q1/Q4.  The role matrix is the primary authority; a
        :class:`common.models.StaffCapabilityGrant` adds one named capability to
        one person, optionally for one branch.  ``branch_id`` therefore narrows
        an org-wide grant to the branch being acted on: a grant recorded for
        Branch B does not answer yes for Branch C.

        A revoked grant is absent from ``capability_grants`` (they are loaded
        with ``status = 'active'`` only), so revocation needs no cache to clear.

        **VS-05 (`POB-05`) — reception can be disabled.**  When the
        organisation has turned reception off, a ``receptionist`` holds no
        capability at all, whatever the matrix or a grant says: the refusal is
        server-side and applies to every route that asks this question or uses
        :func:`require_permission`.  Turning it off is prospective only — the
        person's row, assignment and history are untouched, and re-enabling
        restores exactly the role's authority.
        """
        if self.role == "receptionist" and not self.reception_enabled:
            return False
        from .permissions import check_granted
        granted = [
            row["capability"] for row in self.capability_grants
            if branch_id is None or row.get("branch_id") in (None, branch_id)
        ]
        return check_granted(capability, self.role, granted)

    @property
    def is_super_admin(self) -> bool:
        """Platform administrator, derived from the explicit capability matrix.

        Q-1: this used to compare ``self.role == "super_admin"``.  It now asks
        the matrix, so the capability is enumerable, testable and revocable in
        one place instead of being hard-coded in every service.
        """
        from .permissions import check as perm_check
        return perm_check(PLATFORM_ADMIN, self.role)

    @property
    def can_cross_org(self) -> bool:
        """May this caller act outside its own organization? (Q-1)

        Only the platform administrator's ``platform.cross_org`` capability
        answers yes; no tenant-level role does.
        """
        from .permissions import check as perm_check
        return perm_check(PLATFORM_CROSS_ORG, self.role)

    @property
    def is_org_admin(self) -> bool:
        return self.role == "org_admin"

    @property
    def is_branch_admin(self) -> bool:
        return self.role == "branch_admin"

    @property
    def is_organization_wide(self) -> bool:
        """May this caller act on the **organization**, not on one branch?

        PO decision ``POB-32`` (2026-12-13, ``VS-02`` ``VT-OPEN-1``).  Before this
        property the same three-way question — *is the caller organization-wide?* —
        was written out by hand at ``organization/main.py::my_branches`` and
        ``identity/main.py::switch_session`` (as the ``organization_wide``
        argument of :func:`common.branch_scope.permitted_branches`), and a third
        route now needs it.  One definition, three readers, so the answers cannot
        drift:

        * ``org_admin`` — the tenant administrator, organization-wide by role;
        * ``super_admin`` — the platform administrator, by capability (``Q-1``;
          the role is asked through :attr:`is_super_admin`, never by string);
        * a holder of ``platform.cross_org`` — platform support and operations.

        A **``branch_admin`` is deliberately not organization-wide**, even now
        that ``POB-32`` grants it ``branch.manage``.  Its authority is the branch
        its token carries: the branch **write** route applies
        ``require_branch_access`` after loading the row, so another branch is the
        non-disclosing 404, and branch **creation** — which adds a branch to the
        organization and therefore has no branch to be confined to — is refused
        to it outright.
        """
        return is_organization_wide_role(self.role)

    @property
    def is_staff(self) -> bool:
        return self.role in ("receptionist", "branch_admin", "assistant",
                             "floor_assistant", "doctor_assistant")


# ---------------------------------------------------------------------------
# Dependencies
# ---------------------------------------------------------------------------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> AuthContext:
    """FastAPI dependency: extract and validate current user from Bearer token."""
    if credentials is None:
        raise HTTPException(401, "authentication required")
    payload = decode_token(credentials.credentials)
    uid = payload.get("sub")
    org = payload.get("org")
    role = payload.get("role")
    if not uid or not org or not role:
        raise HTTPException(401, "invalid token claims")
    session = SessionFactory()
    try:
        user = session.query(StaffUser).filter(StaffUser.id == uid).first()
        if not user:
            raise HTTPException(403, "user not found")
        if user.status != "active":
            raise HTTPException(403, "account is not active")
        # VS-04-FU-01: the effective role and branch come from the dated
        # assignment rows (one shared helper, so this dependency and
        # get_optional_user() cannot disagree).  The token's role/branch claims
        # are advisory; a switched session's chosen branch is re-validated here
        # on every request (DR-WORK-03).
        (role, branch, assigned, grants, floor_id,
         reception_enabled) = _resolve_principal(session, user, payload)
    finally:
        session.close()
    return AuthContext(
        user_id=uid, organization_id=org,
        branch_id=branch, role=role,
        username=user.username, locale=user.locale or "en",
        status=user.status or "active", token_payload=payload,
        doctor_id=user.doctor_id,
        # NOTE: ``assigned`` is None only when the assignment table does not
        # exist yet (pre-migration).  An unassigned staff member must carry an
        # empty list, never None: ``list(None)`` would raise.
        assigned_doctor_ids=list(assigned or []),
        capability_grants=grants,
        floor_id=floor_id,
        reception_enabled=reception_enabled,
    )
def get_optional_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> Optional[AuthContext]:
    """Like get_current_user but returns None instead of raising on error."""
    if credentials is None:
        return None
    try:
        payload = decode_token(credentials.credentials)
        uid = payload.get("sub")
        org = payload.get("org")
        role = payload.get("role")
        if not uid or not org or not role:
            return None
        session = SessionFactory()
        try:
            user = session.query(StaffUser).filter(StaffUser.id == uid).first()
            if not user or user.status != "active":
                return None
            # VS-04-FU-01: same shared resolution as get_current_user().  A
            # refusal (unresolvable history, revoked switched branch) becomes
            # "no authenticated principal" here, which is the fail-closed answer
            # for the optional-auth routes.
            (role, branch, assigned, grants, floor_id,
             reception_enabled) = _resolve_principal(session, user, payload)
        finally:
            session.close()
        return AuthContext(
            user_id=uid, organization_id=org,
            branch_id=branch, role=role,
            username=user.username, locale=user.locale or "en",
            status=user.status or "active", token_payload=payload,
            doctor_id=user.doctor_id,
            # Same contract as get_current_user(): None means the assignment
            # table is absent (pre-migration), so an empty list is carried.
            assigned_doctor_ids=list(assigned or []),
            capability_grants=grants,
            floor_id=floor_id,
            reception_enabled=reception_enabled,
        )
    except (jwt.PyJWTError, HTTPException):
        return None


def require_permission(resource: str):
    """Dependency factory: raise 403 if the authenticated user lacks a permission.

    Usage::

        @router.get("/patients")
        def list_patients(
            ...,
            auth: AuthContext = Depends(require_permission("patient.read")),
        ):
            ...
    """
    from .permissions import check_granted

    def _dependency(auth: AuthContext = Depends(get_current_user)) -> AuthContext:
        # VS-05: one gate for every caller — role matrix, explicit grant, and
        # the reception setting of the organisation (`AuthContext.has_capability`).
        if not auth.has_capability(resource):
            raise HTTPException(403, "insufficient permissions")
        return auth

    return _dependency


def require_self_or_permission(resource: str, param: str = "user_id"):
    """Dependency factory: the caller's **own** record, *or* *resource* for anyone else's.

    Reading your own staff record is not a directory read — it is the read a
    profile screen performs — so it needs no capability.  Reading *somebody
    else's* record is a directory act and needs one.  This factory expresses that
    asymmetry once, instead of leaving a handler to decide it after the lookup.

    The first user is ``WPA-1`` `F-2.1` (`VS-01` criterion 1):
    ``GET /api/v1/staff/users/{user_id}`` depended on authentication only while
    its sibling list route required ``staff.read``, so every authenticated role —
    ``assistant`` included, which holds no ``staff.*`` capability at all — could
    read any colleague's ``email`` and ``mobile`` inside its own branch.

    ``self`` is decided from the **path parameter** named *param*, compared with
    the ``sub`` claim of the verified token.  It is never taken from the body, a
    query string or a header (``.clinerules`` §3: the principal is derived from
    the token, never from the request).

    Ordering is deliberate: the decision is made here, **before** the handler
    looks the row up, so a colleague read is answered ``403`` whether or not the
    identifier exists.  A check placed after the lookup would make the route an
    existence oracle for exactly the roles it is meant to exclude.

    A refusal is a normal permission denial and is recorded by the service-wide
    denial middleware (``common/denial_audit.py``) like every other one —
    ``.clinerules`` §3, denials are recorded and never silently swallowed.

    Usage::

        @router.get("/api/v1/staff/users/{user_id}")
        def get_staff_user(
            user_id: str,
            auth: AuthContext = Depends(require_self_or_permission("staff.read")),
        ):
            ...
    """
    from .permissions import check_granted

    def _dependency(request: Request,
                    auth: AuthContext = Depends(get_current_user)) -> AuthContext:
        target = request.path_params.get(param)
        if target is not None and target == auth.user_id:
            return auth
        if not auth.has_capability(resource):
            raise HTTPException(403, "insufficient permissions")
        return auth

    return _dependency


def require_any_permission(*resources: str):
    """Dependency factory: raise 403 unless the caller holds **at least one**.

    A route that two different capabilities legitimately open needs to say so in
    one place, rather than nesting routers or re-implementing the check in the
    handler.  The first user is the clinic-session write path
    (AMSDP-SCHED-MULTI-DIM-01 / owner decision D-1): ``schedule.manage`` holds it
    by role for the administrative roles, and the front desk holds the narrow
    ``schedule.session.create`` instead.

    *Any* of the named capabilities is enough — this is a deliberate widening of
    the **route's** entrance, not of any role: which roles hold which capability
    is still decided solely by :mod:`common.permissions`, and the handler's
    branch, tenant and doctor-scope checks are unchanged.

    Usage::

        auth: AuthContext = Depends(
            require_any_permission("schedule.manage", "schedule.session.create"))
    """
    from .permissions import check_granted

    def _dependency(auth: AuthContext = Depends(get_current_user)) -> AuthContext:
        if not any(auth.has_capability(resource) for resource in resources):
            raise HTTPException(403, "insufficient permissions")
        return auth

    return _dependency


def _organization_of_branch(branch_id: str) -> Optional[str]:
    """Owning organization of *branch_id*, or ``None`` when it cannot be read.

    Used only to attribute a platform access event to the tenant it touched, so
    it must never raise: an audit-attribution lookup may not break the request.
    """
    session = SessionFactory()
    try:
        row = session.query(Branch).filter(Branch.id == branch_id).first()
        return row.organization_id if row else None
    except Exception:                                    # pragma: no cover
        return None
    finally:
        session.close()


def record_platform_access(auth: "AuthContext", target_org_id: str, *,
                          target_type: str = "organization",
                          target_id: Optional[str] = None,
                          branch_id: Optional[str] = None,
                          service: str = "platform") -> None:
    """Record one platform administrator cross-organization access (Q-1 §6).

    The row is written into the **target** organization's trail, so the tenant
    that owns the data can see that platform support touched it; the caller's own
    organization is preserved in ``after``.  Best effort: a failure to record is
    logged and never turned into an error, because the caller has already been
    authorized and the response must not change.
    """
    org_id = target_org_id or _organization_of_branch(branch_id or "")
    if not org_id:
        logger.warning(
            "platform access not recorded: no target organization for %s %s",
            target_type, target_id or branch_id or "?")
        return
    session = SessionFactory()
    try:
        record_audit(
            session, service=service, org_id=org_id,
            branch_id=branch_id or "",
            action="platform.cross_org.access",
            target_type=target_type,
            target_id=target_id or branch_id or org_id,
            actor_id=auth.user_id, actor_role=auth.role,
            after={"capability": PLATFORM_CROSS_ORG,
                   "actor_organization_id": auth.organization_id,
                   "target_organization_id": org_id},
            reason="platform administrator cross-organization access",
        )
        session.commit()
    except Exception:                                    # pragma: no cover
        session.rollback()
        logger.warning(
            "platform access audit row could not be written for %s %s",
            target_type, target_id or branch_id or org_id)
    finally:
        session.close()


def require_org_access(target_org_id: str, service: str = "platform"):
    """Dependency factory: refuse unless the user may act on target_org_id.

    The caller's own organization is the only one it may act on.  A different
    organization is allowed **only** for a caller holding the platform
    ``platform.cross_org`` capability (owner decision Q-1), and that access is
    written to the target organization's audit trail.

    Sequence 4 (WP3/WP8): a foreign organization is a **non-disclosing 404**,
    never 403.  ``.clinerules`` §3 forbids 403 here because it would confirm
    that the identifier exists in another tenant — an existence oracle.  The new
    Sequence 3 modules (``organization/notification_config.py``, queue recovery,
    PQT, DQDS) already answer 404; this helper now matches them.
    """
    def _dependency(auth: AuthContext = Depends(get_current_user)) -> AuthContext:
        if auth.organization_id == target_org_id:
            return auth
        if not auth.can_cross_org:
            raise HTTPException(404, "not found")
        record_platform_access(auth, target_org_id, service=service)
        return auth
    return _dependency


def require_branch_access(target_branch_id: Optional[str], service: str = "platform"):
    """Dependency factory: refuse unless the user may act on target_branch.

    org_admin can access any branch in their org.  Branch-scoped users must match
    their token branch to target.  A caller from outside the branch is allowed
    **only** with the platform ``platform.cross_org`` capability (Q-1), and that
    access is audited.

    A **mismatched** branch is a non-disclosing 404 (never 403), for the same
    reason as :func:`require_org_access`.  A missing ``target_branch_id`` for a
    branch-scoped caller is not a tenant disclosure — it says something about
    the caller's own token — so it stays a 403 ("branch scope required").
    """
    def _dependency(auth: AuthContext = Depends(get_current_user)) -> AuthContext:
        if auth.is_org_admin:
            return auth
        if target_branch_id and auth.branch_id != target_branch_id:
            if not auth.can_cross_org:
                raise HTTPException(404, "not found")
            record_platform_access(auth, "", target_type="branch",
                                   target_id=target_branch_id,
                                   branch_id=target_branch_id, service=service)
            return auth
        if not target_branch_id and auth.branch_id:
            raise HTTPException(403, "branch scope required")
        return auth
    return _dependency


def branch_accessible(auth: AuthContext, branch_id: Optional[str]) -> bool:
    """True if the authenticated actor may act on *branch_id*.

    ``org_admin`` and callers holding ``platform.cross_org`` may act on any
    branch; every other branch-scoped actor must match their token's branch.
    A ``None`` target imposes no branch constraint.

    The check is deliberate: a caller must never be able to reach another
    branch's data merely by supplying a branch identifier it is not
    authorized for.  Organization scope is enforced separately (the queried
    rows are already filtered to ``auth.organization_id``), so this helper
    only decides branch reachability within that tenant.
    """
    if branch_id is None:
        return True
    if auth.is_org_admin or auth.can_cross_org:
        return True
    return auth.branch_id == branch_id