"""AMSDP Organization & Branch Service — BR §3–§5.

PostgreSQL-backed with auth/authorization via common infrastructure.
"""

from fastapi import FastAPI, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from common.config import ORG_TYPES, ORG_TYPE_DEFAULT, normalise_org_type
from common.database import SessionFactory
from common.models import Organization, Branch
from common.auth import (
    PLATFORM_ADMIN, AuthContext, get_current_user,
    require_branch_access, require_permission, require_org_access,
)
from common.audit import record_audit
from common.branch_scope import permitted_branches
from common.health import install_health
from common.denial_audit import install_denial_audit

app = FastAPI(title="AMSDP Organization Service")
install_health(app, "organization")
# Q-2: every 403/404/422 answered by this service is written to the audit trail.
install_denial_audit(app, "organization")

# Sequence 3 — organization notification settings (BR §35–§36, PQV §D).
try:
    from .notification_config import router as notification_router
except ImportError:
    from notification_config import router as notification_router
app.include_router(notification_router)

# AMSDP-APPT-OWNER-DECISIONS-01 (Q1/Q5) — the outside-session ("unscheduled")
# policy: a per-doctor daily limit and an on/off switch, changed only through an
# audited administrative call.
try:
    from .appointment_config import router as appointment_config_router
except ImportError:
    from appointment_config import router as appointment_config_router
app.include_router(appointment_config_router)

# AMSDP-FACILITY-DOCTOR-01 — facility hierarchy: floors, departments, chambers
# and the organization's speciality catalogue.  Mounted here because every one
# of those entities belongs to a branch or an organization.
try:
    from .facility import router as facility_router
except ImportError:
    from facility import router as facility_router
app.include_router(facility_router)

# QUE-006 / W3 — language and voice configuration.  The voice-pack registry and
# its lifecycle live in ``voice_packs``; the platform defaults and the
# organisation override live in ``announcement_config``.  Both are additive: no
# existing route, model or permission changes, and the policy that decides who
# may do what is in ``voice_pack_policy`` (stdlib only, unit-tested).
try:
    from .voice_packs import router as voice_packs_router
except ImportError:
    from voice_packs import router as voice_packs_router
app.include_router(voice_packs_router)

try:
    from .announcement_config import router as announcement_config_router
except ImportError:
    from announcement_config import router as announcement_config_router
app.include_router(announcement_config_router)

# QUE-006 / DEV-1 (owner decision D) — whether a doctor may call their own
# patient forward.  Organization policy, defaulted from the facility type and
# enforced by the queuing service on the `call` action; reading is open to the
# organization's own staff so the queue page can offer the control only where
# it is allowed.
try:
    from .queue_calling_config import router as queue_calling_config_router
except ImportError:
    from queue_calling_config import router as queue_calling_config_router
app.include_router(queue_calling_config_router)

# MP-10 / BR §24–§25 — the walk-in placement policy.  A facility setting now:
# the platform administrator defines the available options, the facility
# administrator selects one, and the queuing service reads the effective value
# through ``common.config`` instead of trusting a request body.
try:
    from .walk_in_config import router as walk_in_config_router
except ImportError:
    from walk_in_config import router as walk_in_config_router
app.include_router(walk_in_config_router)

# 2026-11-30 — Include Doctor's Name in Queue Announcements (supersedes
# OD-3 / ANN-007). Three surfaces, three authorities: the platform policy
# (``platform.admin``), the organization-wide decision (``org.manage``) and the
# per-branch override. Reading is open to the organization's own members; writing
# needs the capability the authority holds; a foreign org/branch is a 404.
try:
    from .doctor_name_announcement import (
        router as doctor_name_router,
        branch_router as doctor_name_branch_router,
        platform_router as doctor_name_platform_router,
    )
except ImportError:
    from doctor_name_announcement import (  # type: ignore
        router as doctor_name_router,
        branch_router as doctor_name_branch_router,
        platform_router as doctor_name_platform_router,
    )
app.include_router(doctor_name_router)
app.include_router(doctor_name_branch_router)
app.include_router(doctor_name_platform_router)

# P-DRS-3 (2026-12-02) — the doctor directory's visibility.  An administrator
# chooses between "own profile only" (default) and a read-only directory of the
# doctor's own branch; the doctor service enforces the choice on list, detail and
# search.  Reading is open to the organization's own members (the doctors screen
# has to know the mode); writing needs `org.manage`, which no doctor holds.
try:
    from .doctor_directory_config import router as doctor_directory_config_router
except ImportError:
    from doctor_directory_config import router as doctor_directory_config_router
app.include_router(doctor_directory_config_router)

# VS-05 (`POB-05`) — reception as an optional role per organisation.  Reading
# needs `facility.read` (every tenant role); writing the organization-wide
# setting needs `org.manage`.  When it is off, `common.auth` refuses the
# receptionist capability server-side for this tenant.
try:
    from .reception_config import router as reception_config_router
except ImportError:
    from reception_config import router as reception_config_router
app.include_router(reception_config_router)

# VS-11 — tenant settings summary, platform console, tenant-consented support
# grants and the grant-gated business summary.  Two planes in one router: the
# platform routes answer a tenant role with the non-disclosing 404 (criterion 2)
# and the tenant routes are scoped to the token's own organisation.
try:
    from .platform_console import router as platform_console_router
except ImportError:
    from platform_console import router as platform_console_router
app.include_router(platform_console_router)

# VS-03 — self-service organisation onboarding.  Deliberately mounted on the
# service that owns organisations: the route is the one *unauthenticated* act in
# the platform (its caller has no principal yet), and it provisions an
# organization, a first branch, an Org Admin and that person's managed
# membership in a single transaction.  Being in this process means the route
# reaches the same models and the same `organization.onboarded` audit trail as
# the platform-level `POST /api/v1/orgs`, without a ninth deployment.
try:
    from .onboarding import router as onboarding_router
except ImportError:
    from onboarding import router as onboarding_router
app.include_router(onboarding_router)




# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------

class OrgCreate(BaseModel):
    name: str
    code: str
    timezone: str = "Asia/Dhaka"
    locale: str = "bn"
    #: POB-01 organisation type.  Validated in the handler, not here, so a
    #: refusal names the approved set in the same shape every other validation
    #: in this service uses (``facility._clean_*``).
    facility_type: str = ORG_TYPE_DEFAULT
    address: str = ""
    config: dict = {}

class OrgUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    timezone: Optional[str] = None
    locale: Optional[str] = None
    #: ``VS-02``: the organisation's type is editable.  ``POB-01`` says which
    #: values exist; changing it is ``org.manage`` work and is audited with its
    #: before and after values like every other field on this event.
    facility_type: Optional[str] = None
    status: Optional[str] = None

class OrgResponse(BaseModel):
    id: str; name: str; code: str; timezone: str; locale: str
    facility_type: str; address: str; status: str; created_at: str

class BranchCreate(BaseModel):
    organization_id: str
    name: str
    code: str
    address: str = ""
    phone: Optional[str] = None
    config: dict = {}

class BranchUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = None

class BranchResponse(BaseModel):
    id: str; organization_id: str; name: str; code: str
    address: str; phone: Optional[str]; status: str; created_at: str


def _org_to_dict(o):
    return OrgResponse(id=o.id, name=o.name, code=o.code,
        timezone=o.timezone, locale=o.locale,
        facility_type=o.facility_type, address=o.address or "",
        status=o.status or "active",
        created_at=str(o.created_at) if o.created_at else "").dict()

def _branch_to_dict(b):
    return BranchResponse(id=b.id, organization_id=b.organization_id,
        name=b.name, code=b.code, address=b.address or "",
        phone=b.phone, status=b.status or "active",
        created_at=str(b.created_at) if b.created_at else "").dict()


#: The organization statuses a request may set.  ``VS-02`` P4: an organization
#: or branch is **deactivated, never deleted**, so the vocabulary is these two
#: values and nothing else.  A typo used to be stored verbatim — a row could sit
#: at ``"Active"`` or ``"suspend"`` and be invisible to every ``status == "active"``
#: filter — so the write path now refuses anything outside this tuple with a 422
#: rather than accepting a status no reader understands.
_ORG_STATUSES = ("active", "inactive")


def _clean_org_type(value) -> str:
    """Return the canonical POB-01 slug for *value*, or refuse it with a 422.

    ``normalise_org_type`` (``common/config``) owns the vocabulary and its input
    aliases; this function only turns its "not approved" answer into a refusal
    that names the approved set.  Nothing is coerced or guessed: an unknown
    value is refused rather than silently replaced by the default, because a
    caller that asked for ``"nursing_home"`` must learn it does not exist.
    """
    slug = normalise_org_type(value)
    if not slug:
        raise HTTPException(
            422, "facility_type must be one of " + ", ".join(ORG_TYPES))
    return slug


def _clean_status(value) -> Optional[str]:
    """Normalise an organization/branch status, or refuse an unknown one."""
    if value is None:
        return None
    status = str(value).strip().lower()
    if status not in _ORG_STATUSES:
        raise HTTPException(
            422, "status must be one of " + ", ".join(_ORG_STATUSES))
    return status


def _refuse_settings_at_creation(config) -> None:
    """Refuse a ``config`` blob supplied to ``POST /api/v1/orgs``.

    ``VS-02`` P4 is explicit: per-organisation settings are *stored here and
    activated later, never silently switched on*.  Every setting this platform
    has is written through its own audited endpoint — ``appointment-config``,
    ``walk-in-config``, ``queue-calling-config`` and the rest — so accepting a
    settings blob at provisioning time would be a second, **unaudited** write
    path that could enable a policy with no ``*.updated`` event naming the actor
    (for example a doctor-only default under ``queue_calling_config``).

    An empty object is allowed, because it asks for nothing.
    """
    if config:
        raise HTTPException(
            422, "organization settings are not accepted at creation; set them "
                 "through their own audited configuration endpoints")


def _code_taken(session, model, code: str, *, org_id: Optional[str] = None,
                exclude_id: Optional[str] = None) -> bool:
    """Whether *code* is already used — compared case-insensitively.

    ``organizations.code`` is unique platform-wide and ``branches.code`` is
    unique per organization (``uq_branch_org_code``), but both constraints
    compare exactly, so ``main`` and ``MAIN`` would both be accepted.  They read
    as the same code to a person, and a branch code is part of the queue-display
    URL (``/display/{org_code}/{branch_code}``), so the duplicate check here is
    case-insensitive.  Stored values are **not** rewritten: existing rows keep
    the casing they were created with.
    """
    query = session.query(model.id).filter(func.lower(model.code) == code.lower())
    if org_id is not None:
        query = query.filter(model.organization_id == org_id)
    if exclude_id is not None:
        query = query.filter(model.id != exclude_id)
    return session.query(query.exists()).scalar()


#: The organization fields ``PATCH /api/v1/orgs/{org_id}`` may change — and therefore
#: the whole set its audit snapshot has to carry.  ``code`` is absent because the
#: endpoint cannot change it (it is the tenant's stable key and appears in public
#: queue-display URLs), and ``config`` because the JSON blob is not part of what the
#: event has to say; identity columns are left out on purpose: ``id`` and
#: ``created_at`` never move here, and the event's own columns already name the
#: entity, its tenant and its time.
#:
#: ``facility_type`` **was** in the "absent" list, with the reason "the endpoint
#: cannot change them".  ``VS-02`` (POB-01) makes the organisation's type an
#: editable, validated field, so the reason no longer holds and the field moves
#: into the snapshot: a type change is now visible as ``before.facility_type`` →
#: ``after.facility_type`` in the trail instead of being an untracked edit.
_ORG_AUDITED_FIELDS = ("name", "address", "timezone", "locale", "facility_type",
                       "status")



def _org_snapshot(org) -> dict:
    """The audited organization state, read from *org* — never from the request body.

    O-DPICK1-1b: call this **before** the update is applied as well as after it.
    Until the ``before`` half was taken first, ``update_org`` built both halves from
    the already-mutated row, so every ``organization.updated`` event claimed the
    change had already happened — and it named only ``name`` and ``status``, so an
    address, timezone or locale edit was recorded as if nothing at all had changed
    (``docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md`` §12,
    O-DPICK1-1b).  Values are recorded exactly as the column holds them, so a
    before/after pair can be compared with the row itself.
    """
    return {field: getattr(org, field) for field in _ORG_AUDITED_FIELDS}


#: The branch fields ``PATCH /api/v1/branches/{branch_id}`` may change — which is
#: therefore the whole set its audit snapshot has to carry.  Identity columns are
#: left out on purpose: ``id``, ``organization_id`` and ``created_at`` never move
#: here, and the event's own columns already name the entity, its tenant and its
#: time.
_BRANCH_AUDITED_FIELDS = ("name", "address", "phone", "status")


def _branch_snapshot(branch) -> dict:
    """The audited branch state, read from *branch* — never from the request body.

    O-DPICK1-1: call this **before** the update is applied as well as after it.
    Until the ``before`` half was taken first, ``update_branch`` built both halves
    from the already-mutated row, so every ``branch.updated`` event claimed the
    change had already happened and the trail could not say what the branch was
    (``docs/audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md`` §9,
    O-DPICK1-1).  Values are recorded exactly as the column holds them, so a
    before/after pair can be compared with the row itself.
    """
    return {field: getattr(branch, field) for field in _BRANCH_AUDITED_FIELDS}


# ---------------------------------------------------------------------------
# Organization endpoints
# ---------------------------------------------------------------------------

@app.post("/api/v1/orgs", status_code=201)
def create_org(
    data: OrgCreate,
    auth: AuthContext = Depends(require_permission(PLATFORM_ADMIN)),
):
    """Provision a new organization — **platform-level only**.

    PO decision POB-29 (2026-12-11): *"An Organization Admin must NOT be allowed
    to create another organization. Organization creation is a platform-level
    responsibility."*  WPA-1 finding F-1 recorded that this route was gated on
    ``org.create``, a capability ``org_admin`` held, so any tenant administrator
    could provision a new tenant — unbounded and unattributable to the platform.

    Why ``platform.admin`` and not merely "``org.create``, now that ``org_admin``
    no longer holds it": tenant provisioning is what ``PLATFORM_CAPABILITIES``
    exists for (``common/permissions.py``, owner decision Q-1), and
    ``platform.admin`` is the capability the effective platform definition —
    ``AuthContext.is_super_admin`` — actually reads.  Gating on the capability
    itself means the rule holds even if a future matrix change ever hands
    ``org.create`` to another tenant role; the route cannot be widened by
    editing a list, only by editing this line.

    Nothing else is added: there is no prior tenant to check, so
    ``require_org_access`` has nothing to compare against — the request body
    *is* the new tenant's identity.  The ``organization.created`` audit event is
    unchanged and still names the actor, their role and the new organization.

    ``VS-02`` (POB-01) adds three refusals to this route, none of which widen it:

    * ``facility_type`` must name an approved organisation type — a 422 that
      lists the four, instead of storing whatever arrived;
    * ``code`` must not already exist, compared **case-insensitively** and
      answered as a 409.  ``organizations.code`` is unique, so before this the
      duplicate surfaced as an ``IntegrityError`` — a 500 with no explanation;
    * a non-empty ``config`` is refused (see ``_refuse_settings_at_creation``):
      settings are written through their own audited endpoints, never
      provisioned silently.
    """
    facility_type = _clean_org_type(data.facility_type)
    _refuse_settings_at_creation(data.config)
    session = SessionFactory()
    try:
        import uuid
        if _code_taken(session, Organization, data.code):
            raise HTTPException(
                409, f"an organization with the code {data.code!r} already exists")
        payload = data.dict()
        payload["facility_type"] = facility_type
        org = Organization(id=str(uuid.uuid4()), **payload)
        session.add(org)
        session.flush()
        record_audit(session, service="organization", org_id=org.id,
            action="organization.created", target_type="organization", target_id=org.id,
            actor_id=auth.user_id, actor_role=auth.role,
            after={"name": org.name, "code": org.code, "facility_type": org.facility_type})
        session.commit()
        return _org_to_dict(org)
    except IntegrityError:
        # The pre-check above is the deterministic answer; this is the race —
        # two provisioning requests naming the same code at once.  Either way the
        # client gets the same conflict, never a 500.
        session.rollback()
        raise HTTPException(
            409, f"an organization with the code {data.code!r} already exists")
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@app.get("/api/v1/orgs")
def list_orgs(
    auth: AuthContext = Depends(require_permission("org.read")),
):
    session = SessionFactory()
    try:
        q = session.query(Organization)
        if not auth.is_super_admin:
            q = q.filter(Organization.id == auth.organization_id)
        return [_org_to_dict(o) for o in q.all()]
    finally:
        session.close()


@app.get("/api/v1/orgs/{org_id}")
def get_org(
    org_id: str,
    auth: AuthContext = Depends(require_permission("org.read")),
):
    require_org_access(org_id)(auth)
    session = SessionFactory()
    try:
        org = session.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            # The body must match ``require_org_access``'s refusal exactly
            # ("not found"): a missing id and a foreign id are the same answer,
            # down to the bytes, or the difference is an existence oracle.
            raise HTTPException(404, "not found")
        return _org_to_dict(org)
    finally:
        session.close()


@app.patch("/api/v1/orgs/{org_id}")
def update_org(
    org_id: str, data: OrgUpdate,
    auth: AuthContext = Depends(require_permission("org.manage")),
):
    require_org_access(org_id)(auth)
    session = SessionFactory()
    try:
        org = session.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            raise HTTPException(404, "not found")
        # O-DPICK1-1b: the ``before`` half is taken from the persisted row *before*
        # anything is applied to it.  Building it afterwards made both halves of the
        # event identical, so the trail could not say what the organization was.
        before = _org_snapshot(org)
        for field in _ORG_AUDITED_FIELDS:
            val = getattr(data, field, None)
            if val is None:
                continue
            # VS-02: the two fields this route now accepts that need the shared
            # vocabulary rather than a raw assignment — an organisation type
            # (POB-01) and a status a reader can actually filter on.
            if field == "facility_type":
                val = _clean_org_type(val)
            elif field == "status":
                val = _clean_status(val)
            setattr(org, field, val)
        # The ``after`` half is read from the state the database has accepted rather
        # than from the pending Python attributes — the same order ``scheduling``
        # uses for ``schedule.updated`` and ``update_branch`` uses for
        # ``branch.updated``.
        session.flush()
        record_audit(session, service="organization", org_id=org.id,
            action="organization.updated", target_type="organization", target_id=org.id,
            actor_id=auth.user_id, actor_role=auth.role,
            before=before, after=_org_snapshot(org))
        session.commit()
        return _org_to_dict(org)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

# ---------------------------------------------------------------------------
# Branch endpoints
# ---------------------------------------------------------------------------

@app.post("/api/v1/branches", status_code=201)
def create_branch(
    data: BranchCreate,
    auth: AuthContext = Depends(require_permission("branch.manage")),
):
    """Add a branch to the caller's own organization.

    ``VS-02`` P7.5: ``branches`` is unique on ``(organization_id, code)``
    (``uq_branch_org_code``), and this route used to let that constraint fail —
    a duplicate code reached the client as a ``500``.  A code a human typed is a
    conflict a human must be told about, so the duplicate is answered as a
    **409** with a message naming the code, from a case-insensitive pre-check
    *and* from the ``IntegrityError`` handler, because the pre-check alone cannot
    close the race between two concurrent creates.

    PO decision ``POB-32`` (2026-12-13, ``VS-02`` ``VT-OPEN-1``): ``branch.manage``
    is now held by ``branch_admin`` as well, and *creation* is the one branch act
    that cannot be confined to a branch — it adds a branch to the organization and
    has no target row to compare with the caller's scope.  It therefore requires
    an **organization-wide** principal (:attr:`common.auth.AuthContext.
    is_organization_wide`: ``org_admin``, ``super_admin``, ``platform.cross_org``).
    A branch administrator gets a ``403`` — not a ``404``: the caller named its
    *own* organization, which it may already read, so nothing about another tenant
    or another branch is disclosed and hiding the refusal would only make the
    interface lie.  The refusal is recorded by the service's denial-audit hook
    like every other denied write.
    """
    require_org_access(data.organization_id)(auth)
    if not auth.is_organization_wide:
        raise HTTPException(
            403,
            "branch creation is organization-wide; a branch administrator "
            "manages its own branch only")
    session = SessionFactory()
    try:
        import uuid
        org = session.query(Organization).filter(
            Organization.id == data.organization_id).first()
        if not org:
            raise HTTPException(404, "organization not found")
        if _code_taken(session, Branch, data.code, org_id=org.id):
            raise HTTPException(
                409,
                f"a branch with the code {data.code!r} already exists in this "
                "organization")
        branch = Branch(id=str(uuid.uuid4()), **data.dict())
        session.add(branch)
        session.flush()
        record_audit(session, service="organization", org_id=data.organization_id,
            action="branch.created", target_type="branch", target_id=branch.id,
            actor_id=auth.user_id, actor_role=auth.role, branch_id=branch.id,
            after={"name": branch.name, "code": branch.code})
        session.commit()
        return _branch_to_dict(branch)
    except IntegrityError:
        # Two concurrent creates naming the same code: the constraint is the
        # last word, and the answer is the same 409 the pre-check gives.
        session.rollback()
        raise HTTPException(
            409,
            f"a branch with the code {data.code!r} already exists in this "
            "organization")
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@app.get("/api/v1/orgs/{org_id}/branches")
def list_branches(
    org_id: str,
    status: Optional[str] = Query(None),
    auth: AuthContext = Depends(require_permission("branch.read")),
):
    """The organization's branch catalogue, optionally narrowed to one status.

    ``WPA-1`` finding `F-2.4` / PO decision `POB-30` (2026-12-13): the read
    declares ``branch.read``.  The capability already existed for this read and
    was held only by ``branch_admin``, so the gate ships with the four grants that
    make it true for every tenant role — without them the branch switcher and the
    booking form lose their list, which is the `F-2.3` trap again.  Scope is
    unchanged: ``require_org_access`` still answers a foreign organization with
    the non-disclosing 404, and the query still filters by ``organization_id``.

    D-PICK-1 (Product Owner approval, 2026-12-06).  A branch is retired, never
    deleted, so the catalogue still has to answer two different questions:

    * *"which branches exist in my organization?"* — the branch-management screen,
      which must keep showing a retired branch so an administrator can inspect it
      and reactivate it.  That is the default (no ``status``), unchanged.
    * *"which branches may I choose for new work?"* — every operating picker.  It
      asks for ``?status=active`` and the **server** answers, so the excluding rule
      cannot be lost by a client that forgets it (``.clinerules`` §3: the interface
      is never the safety boundary).

    An unknown value is a 422 rather than a silently ignored filter: a typo must not
    read as "no filtering" and hand back a retired branch to a picker.
    """
    wanted = str(status or "").strip().lower()
    if wanted and wanted not in ("active", "inactive"):
        raise HTTPException(422, "status must be active or inactive")
    require_org_access(org_id)(auth)
    session = SessionFactory()
    try:
        query = session.query(Branch).filter(Branch.organization_id == org_id)
        if wanted:
            query = query.filter(Branch.status == wanted)
        branches = query.all()
        return [_branch_to_dict(b) for b in branches]
    finally:
        session.close()


@app.get("/api/v1/branches/{branch_id}")
def get_branch(
    branch_id: str,
    auth: AuthContext = Depends(require_permission("branch.read")),
):
    """One branch, inside the caller's own organization.

    ``WPA-1`` finding `F-2.4` / PO decision `POB-30` (2026-12-13): the read
    declares ``branch.read``, granted to every tenant role in the same change.
    The scope check stays where it was — the row is fetched, then
    ``require_org_access`` compares its ``organization_id`` with the token's, so
    another tenant's branch is the non-disclosing 404 an unknown id gets
    (``.clinerules`` §3) and never a 403 that would confirm the id exists.
    """
    session = SessionFactory()
    try:
        branch = session.query(Branch).filter(Branch.id == branch_id).first()
        if not branch:
            raise HTTPException(404, "not found")
        require_org_access(branch.organization_id)(auth)
        return _branch_to_dict(branch)
    finally:
        session.close()


@app.patch("/api/v1/branches/{branch_id}")
def update_branch(
    branch_id: str, data: BranchUpdate,
    auth: AuthContext = Depends(require_permission("branch.manage")),
):
    """Edit or deactivate one branch — inside the caller's own branch scope.

    ``VS-02`` P9 and acceptance criterion 3 ("cross-tenant **and cross-branch**
    writes return 404 and are audited"): this route checked the organization and
    then wrote the row, with no branch-scope check at all.  At the time it was
    written no role both held ``branch.manage`` and carried a branch-stamped
    token, so the gap was one future grant away from being reachable; **PO
    decision ``POB-32`` (2026-12-13) made that grant** by extending
    ``branch.manage`` to ``branch_admin``, and with it this check stopped being
    defence in depth and became the live confinement it was written for.
    ``require_branch_access`` runs after the row is loaded — the same order
    ``organization/facility.py::_scoped_branch`` uses — so a branch outside the
    caller's scope answers the non-disclosing 404 an unknown id gets, a
    branch-stamped token with no branch of its own fails closed the same way, the
    refusal is recorded by the service's denial-audit hook, and an
    organization-wide administrator (``org_admin``, ``super_admin``) is
    unaffected.  The helper's contract and the live path are both pinned by
    ``organization/tests/test_vs02_organization_profile_and_facility.py::TestStructuralWriteScope``.

    ``code`` is deliberately not editable here: it is the branch's stable key and
    appears in public queue-display URLs (``/display/{org_code}/{branch_code}``),
    so changing it would silently break a display mounted on a waiting-room wall.
    """
    session = SessionFactory()
    try:
        branch = session.query(Branch).filter(Branch.id == branch_id).first()
        if not branch:
            raise HTTPException(404, "not found")
        require_org_access(branch.organization_id)(auth)
        require_branch_access(branch.id, service="organization")(auth)
        # O-DPICK1-1: the ``before`` half is taken from the persisted row *before*
        # anything is applied to it.  Building it afterwards made both halves of the
        # event identical, so the trail could not say what the branch was.
        before = _branch_snapshot(branch)
        for field in _BRANCH_AUDITED_FIELDS:
            val = getattr(data, field, None)
            if val is None:
                continue
            # VS-02: a branch is deactivated, never deleted, and only with a
            # status the readers understand — `active` or `inactive`.
            if field == "status":
                val = _clean_status(val)
            setattr(branch, field, val)
        # The ``after`` half is read from the state the database has accepted rather
        # than from the pending Python attributes — the same order ``scheduling``
        # uses for ``schedule.updated``.
        session.flush()
        record_audit(session, service="organization", org_id=branch.organization_id,
            action="branch.updated", target_type="branch", target_id=branch.id,
            actor_id=auth.user_id, actor_role=auth.role, branch_id=branch.id,
            before=before, after=_branch_snapshot(branch))
        session.commit()
        return _branch_to_dict(branch)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# ---------------------------------------------------------------------------
# Branch context endpoint — branches the authenticated user may access
# ---------------------------------------------------------------------------

@app.get("/api/v1/me/branches")
def my_branches(auth: AuthContext = Depends(get_current_user)):
    """The branches this principal may work in — computed here, never by the client.

    DR-WORK-03 (Product Owner approval, 2026-12-03).  Before this, a doctor's
    answer was the single branch stamped in their token, so a doctor who serves
    two branches could never be offered the second one — the limitation the
    decision brief raises as **R-4** and DR-WORK-01 could not fix.

    The set now comes from :func:`common.branch_scope.permitted_branches`:

    * an organization-wide principal (``org_admin``, ``super_admin``, a holder of
      ``platform.cross_org``) — every branch of their organization, exactly as
      before;
    * a **doctor** — every branch with an *active* ``doctor_branches`` row for one
      of their assigned doctors, plus the branch their staff record holds when one
      is set;
    * every other role — the branch their staff record holds.  A receptionist or
      assistant working across branches is **Q-3**, still unanswered, and needs a
      migration or an owner decision; nothing is invented here.

    An empty list is honest: a doctor with no active assignment may work nowhere
    yet, and the interface says so instead of defaulting to the organization.

    This list is what the picker *offers*; it is not a grant.  The choice is
    re-validated server-side when a token is re-issued
    (``POST /api/v1/staff/session/branch``) and every read still takes its branch
    from the token's claim, never from the request.
    """
    session = SessionFactory()
    try:
        return permitted_branches(
            session,
            organization_id=auth.organization_id,
            role=auth.role,
            staff_branch_id=auth.branch_id,
            doctor_ids=auth.assigned_doctor_ids,
            # ``POB-32``: the three-way rule (org_admin / super_admin /
            # platform.cross_org) is defined once on the principal, so this
            # caller list and the branch-creation route cannot disagree.
            organization_wide=auth.is_organization_wide,
        )
    finally:
        session.close()
