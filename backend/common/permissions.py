"""AMSDP RBAC permission matrix — BR §8 FINALIZED.

Shared by all services.  The identity/permissions.py module re-exports
these for backward compatibility.

Platform administration (owner decision Q-1, 2026-11-12)
-------------------------------------------------------
``super_admin`` used to hold the bare wildcard ``"*"``, which granted every
string ever passed to :func:`check` — including permissions that do not exist,
and including privileges invented by a future caller.  Q-1 replaces it with an
explicit, reviewable list:

* :data:`PLATFORM_CAPABILITIES` — capabilities that **only** the platform
  administrator holds.  They are the approved platform-administration purpose:
  maintain the platform and support tenants across organizations.
* the clinic capability namespaces (``patient.*``, ``doctor.*``, ``schedule.*``,
  ``appointment.*``, ``queue.*``) plus the concrete administrative
  capabilities (organization / branch / staff / audit) that already exist in
  the matrix.  Nothing is granted that is not already granted to some
  organization-level role, so this is *not* an expansion of authority; it is
  the same vocabulary, enumerated.

An unknown resource is therefore denied for every role, ``super_admin``
included.  A bare ``"*"`` is no longer honoured by :func:`check`.
"""

#: Capabilities reserved for platform administration (Q-1).  No other role may
#: hold these; ``common/auth.py`` and the audit read path use them to decide
#: whether a caller may act outside its own organization.
PLATFORM_CAPABILITIES: tuple[str, ...] = (
    # Maintain the platform itself (tenant provisioning, platform operations).
    "platform.admin",
    # Authorized cross-organization access for tenant support and incident work.
    "platform.cross_org",
)

PERMISSIONS: dict[str, list[str]] = {
    "super_admin": [
        # --- platform administration, this role only (Q-1) -------------------
        *PLATFORM_CAPABILITIES,
        # --- administrative capabilities already in the matrix --------------
        "org.create", "org.read", "org.manage",
        "branch.read", "branch.manage",
        "facility.read", "facility.manage",
        # AMSDP-SYMPTOM-01: the bilingual symptom catalogue is organization
        # configuration like the facility tree — reading it is what the booking
        # form does, managing it (adding/retiring entries) is administrative.
        "symptom.read", "symptom.manage",
        "staff.read", "staff.manage", "audit.read",
        # --- clinic capability namespaces (tenant support), no wider ---------
        "patient.*", "doctor.*", "schedule.*", "appointment.*", "queue.*",
    ],
    "org_admin": [
        # PO decision POB-29 (2026-12-11): organization *creation* is a
        # platform-level responsibility and is **not** a tenant administrator's
        # to perform.  ``org.create`` used to sit here, next to ``org.read``,
        # which let any Organization Admin provision a new tenant (WPA-1 F-1).
        # The endpoint no longer decides on ``org.create`` at all — it requires
        # ``platform.admin`` (``organization/main.py``) — so this removal is the
        # matrix agreeing with the route rather than the route's only defence.
        # What stays: everything an administrator needs *inside* its own tenant.
        "org.read",
        # PO decision POB-30 (2026-12-13) — WPA-1 finding F-2.4.  ``branch.read``
        # existed for exactly this read and was held by ``super_admin`` and
        # ``branch_admin`` alone, so gating the branch directory on it would have
        # taken branch reads away from the one administrator inside the tenant that
        # has them today (``WPA-1`` §E.4).  The grant and the gate ship together:
        # rows 27-28 now declare ``branch.read`` and every tenant role holds it.
        "branch.read",
        "org.manage", "branch.manage",
        # AMSDP-FACILITY-DOCTOR-01: floors / departments / rooms / specialities
        # are organization configuration, so they get their own capability.
        # BMDC verification is *not* a new capability: it is gated on the
        # existing "doctor.manage" (inside the "doctor.*" namespace below), so
        # the matrix gains no invented privilege.
        "facility.read", "facility.manage",
        # AMSDP-SYMPTOM-01 — mirrors super_admin, and is what lets an
        # administrator retrieve retired catalogue entries for review.
        "symptom.read", "symptom.manage",
        "staff.read", "staff.manage",
        # BR §54 / PO-RBAC-02: patient.update is explicit — org_admin may modify
        # patient demographics and operational registration information.
        "patient.read", "patient.search", "patient.create", "patient.update",
        "doctor.*", "schedule.*",
        "appointment.*", "queue.*", "audit.read",
    ],
    "branch_admin": [
        # PO decision POB-32 (2026-12-13) — VS-02 `VT-OPEN-1`.  A **Branch
        # Administrator administers its own branch**, so it holds the write half
        # of the branch capability, not only the read:
        #
        # * ``branch.manage`` opens ``PATCH /api/v1/branches/{id}`` — rename,
        #   re-address, retire and restore — for **the branch in its token**.
        #   The scope is enforced by the route (``require_branch_access`` after
        #   the row is loaded), not by this list: another branch of the same
        #   organization is answered with the non-disclosing 404 an unknown id
        #   gets, and is audited.  A branch-stamped token with no branch of its
        #   own fails closed the same way.
        # * It does **not** open branch *creation*.  ``POST /api/v1/branches``
        #   adds a branch to the organization and so has no branch to be confined
        #   to; that route additionally requires an organization-wide principal
        #   (``common/auth.py::AuthContext.is_organization_wide``), which is why
        #   ``POB-32`` grants no organization-wide privilege here.
        # * ``org.manage`` and every platform capability stay withheld: this is a
        #   branch administrator, not an organization administrator.
        #
        # PO decision POB-34 (2026-12-14) — VS-04 `VT-OPEN-3`.  A **Branch
        # Administrator manages its own branch's staff**, so ``staff.manage``
        # joins the list.  As with `POB-32`'s ``branch.manage``, the *scope* is a
        # route property, not a matrix fact, and every route that spends this
        # capability confines a branch-scoped caller to the branch in its token:
        #
        # * ``POST /api/v1/staff/invitations`` and
        #   ``POST /api/v1/staff/users/{id}/role-assignments`` resolve the branch
        #   through ``identity.staff_admin._branch_for`` — another branch, or no
        #   branch at all, is the non-disclosing 404 an unknown id gets;
        # * ``PATCH /api/v1/staff/users/{id}`` and the role-assignment read
        #   compare the *row's* branch with the token's
        #   (``identity.routes.update_staff_user``,
        #   ``identity.staff_admin._managed_user``);
        # * ``POST /api/v1/staff/users`` requires the branch it creates into to be
        #   the caller's own, and defaults an unnamed branch to it
        #   (``identity.main.create_staff_user``);
        # * ``GET /api/v1/staff/users`` narrows the roster to the caller's branch
        #   (``identity.routes.list_staff``).
        #
        # Still withheld, deliberately: capability *grants* stay organization
        # authority (``identity.routes._granting_authority``) because the grant
        # exists to cross the very boundary this role administers; branch
        # *creation* stays organization-wide (`POB-32`); and the role ladder
        # (``can_grant_role``) still refuses a role at or above the caller's own,
        # so a branch administrator cannot create or promote a peer or an
        # organization administrator.
        "branch.read", "branch.manage", "facility.read", "facility.manage",
        "staff.read", "staff.manage",
        # AMSDP-SYMPTOM-01 — a branch administrator curates the branch's wording.
        "symptom.read", "symptom.manage",
        # BR §54 / PO-RBAC-02: patient.update is explicit — branch_admin may modify
        # patient demographics and operational registration information.
        "patient.read", "patient.search", "patient.create", "patient.update",
        "doctor.*", "schedule.*",
        "appointment.*", "queue.*", "audit.read",
    ],
    "receptionist": [
        "patient.create", "patient.read", "patient.search",
        # Read-only facility access: a receptionist must be able to see which
        # rooms exist at this branch when booking, and must not be able to
        # create or retire them.
        "facility.read",
        # AMSDP-SYMPTOM-01: reading the catalogue is part of taking a booking;
        # nothing here grants the receptionist the ability to change it.
        "symptom.read",
        # PO decision POB-30 (2026-12-13) — WPA-1 finding F-2.4.  Every operating
        # picker and the branch switcher list the organization's branches, and the
        # front desk books into one: a receptionist that could not read the branch
        # directory could not open the booking form.  ``branch.read`` is the read
        # half of a capability whose write half (``branch.manage``) this role does
        # not hold — retiring or editing a branch stays administrative.
        "branch.read",
        # WPA-1 finding F-5 (VS-01 criterion 1): the doctor directory reads —
        # the list, one record, its photograph, its specialities and its branch
        # list — used to need nothing but a valid token, on the argument that
        # "the booking screen needs it".  A screen needing a read is not an
        # authorization decision, so the five reads now declare ``doctor.read``
        # and this is the grant that keeps the booking screen working
        # (``frontend/pages/appointments.js`` loads the directory before it
        # writes an appointment).  It is a *read*: creating, editing, verifying,
        # photographing and branch-assigning a doctor stay on ``doctor.manage``,
        # which this role does not hold.
        "doctor.read",
        "appointment.create", "appointment.read", "appointment.modify",
        # AMSDP-APPT-OWNER-DECISIONS-01 (Q3): check-in is its own capability, not
        # a side effect of appointment.modify.  The front desk holds it; a doctor
        # holds it for their own patients without gaining modify.
        "appointment.check_in",
        # Q1: the front desk may accept an outside-session patient, but only with
        # a recorded reason, under the organization's unscheduled limit, and with
        # an audit event — the capability is separate so it can be withdrawn.
        "appointment.create_unscheduled",
        "queue.view", "queue.reorder", "queue.checkin", "queue.manage",
        # Sequence 3 / BR §27A: staff-confirmed missed-turn recovery.
        "queue.recover", "queue.reposition",
        # AMSDP-SCHED-MULTI-DIM-01 / owner decision D-1 (2026-12-04): the front
        # desk publishes a doctor's clinic **sessions** — the weekday, window and
        # chamber a patient books into — for its **own** branch.  This is a
        # deliberately narrow capability, *not* ``schedule.manage``:
        #
        # * it opens ``POST /api/v1/schedules/{id}/sessions`` and the **empty**
        #   schedule container that route needs, and nothing else;
        # * editing (``PATCH``), retiring (``DELETE``), chamber reassignment,
        #   branch assignment, leave and schedule-change approval, and every
        #   other ``schedule.*`` action stay with the administrative roles;
        # * the branch is the caller's token branch — ``require_branch_access``
        #   and ``scoped_schedule`` answer a non-disclosing 404 for any other, and
        #   the organization still comes from the token, never the body.
        #
        # It is deliberately **not** in the closed grant list: the role is the
        # grant, and a per-staff grant cannot widen it further.
        "schedule.session.create",
        # WPA-1 finding F-2.3 (VS-01 criterion 1): ten scheduling **reads** — the
        # schedule list and one schedule, available slots, a schedule's sessions,
        # a branch's or a doctor's sessions, a schedule's blocks, and the three
        # change-request reads — used to need nothing but a valid token.
        # ``schedule.read`` existed for exactly those routes and was held only by
        # ``doctor``, so the gate could not be added on its own: the front desk's
        # booking form reads a schedule and its availability *before* it writes an
        # appointment (``frontend/pages/appointments.js``), and gating without
        # this grant stops the clinic taking bookings.  The two changes therefore
        # ship together, and this is the *minimum* that keeps booking working:
        # ``schedule.manage`` (edit, retire, hours, blocks, branch assignment) and
        # ``schedule.approve`` (reviewing a change) stay withheld — pinned by
        # ``tests/test_role_coverage.py``.
        #
        # ``assistant`` is deliberately **not** granted.  An assistant holds no
        # ``appointment.create`` and never authors a session, so no approved
        # assistant journey reads a schedule; F-2.3 left the decision open and
        # this is it, with the boundary pinned by
        # ``tests/test_schedule_read_authorization.py``.
        "schedule.read",
    ],
    "doctor": [
        "patient.read", "patient.search",
        "facility.read",
        # PO decision POB-30 (2026-12-13) — WPA-1 finding F-2.4.  A doctor works in
        # one or more branches of the organization and the switch/picker that offers
        # them is populated from the branch directory; the read is confined to the
        # caller's own organization by ``require_org_access``, which is what makes
        # this a directory read rather than a cross-tenant one.
        "branch.read",
        # AMSDP-SYMPTOM-01: a doctor reads what the receptionist recorded.
        "symptom.read",
        # WPA-1 finding F-5: a doctor's own record is reached through the same
        # five directory reads (``frontend/pages/doctors.js`` fetches
        # ``/doctors/{id}/photo``), and the route was open to them before the
        # capability was declared.  The *scope* is unchanged and is what confines
        # it: ``doctor/directory.py`` answers ``own_profile_only`` by default
        # (P-DRS-3), so this grants a doctor their own profile, not a directory.
        "doctor.read",
        "schedule.read", "appointment.read", "queue.view", "queue.consult",
        # DR-WORK-04: a doctor may *ask* for leave or for a change to their
        # availability.  This capability files a **pending request** and nothing
        # else — it creates no block, edits no schedule and cancels no
        # appointment, and it is confined to the doctor's own schedule by the
        # same scope checks the reads already apply.  Reviewing is a different
        # capability (``schedule.approve``), which this role does not hold;
        # administrators hold it through the ``schedule.*`` namespace.
        "schedule.request",
        # AMSDP-APPT-OWNER-DECISIONS-01 (Q1/Q3, Scenario A): a doctor working
        # without a receptionist registers and checks in their own walk-in
        # patients.  Their own, because every route applying these capabilities
        # also enforces ``can_access_doctor`` against the explicit assignment —
        # which fails closed.  ``appointment.modify`` is deliberately NOT granted:
        # cancel, reschedule and transfer stay front-desk work.
        "appointment.create", "appointment.check_in",
        "appointment.create_unscheduled",
        # Sequence 3 / BR §27A.1 + §27A.3: an authorized doctor may confirm a
        # missed turn and reposition within the same queue. This does NOT grant
        # queue.manage (cancel / no-show) or queue.reorder (bulk reorder).
        "queue.recover", "queue.reposition",
    ],
    # VS-05 — the two distinct operational assisting roles (`POB-06`, `POB-07`,
    # `POB-08`; Architecture V1.3.3 §F.2–§F.3).  A Floor Assistant and a Doctor
    # Assistant are different jobs with different scopes and different baskets:
    #
    # * ``floor_assistant`` — branch + floor.  Reads and acts for the doctors
    #   operating on that floor: appointment read / check-in / outside-session
    #   intake, queue view / reorder / check-in / recover, schedule read.
    # * ``doctor_assistant`` — one assigned doctor at a branch and floor.  The
    #   narrower basket: appointment read / check-in, queue view / recover,
    #   schedule read.  No unscheduled intake and no queue reorder.
    #
    # Neither carries any clinical-record capability: `patient.clinical.*` is a
    # different namespace and `check()` denies everything unlisted, so no
    # combination of these grants produces clinical access (`POB-08`, F-I5).
    # Neither holds `patient.create`, `patient.update`, `appointment.modify`,
    # `appointment.create`, `queue.manage`, `schedule.session.create`,
    # `schedule.manage`, `staff.*` or `audit.read`.
    #
    # ``doctor.read`` is granted to both, exactly as the legacy ``assistant``
    # role holds it: WPA-1 finding F-5 gated the five doctor *directory reads*
    # on ``doctor.read`` and the assistant worklist resolves its assigned
    # doctor's record through them.  It is a read, confined by ``doctor_scope``
    # (floor doctors / the assigned doctor); ``doctor.manage`` stays withheld.
    #
    # The legacy ``assistant`` role below is **unchanged**.  Its legatee mapping
    # to one of the two roles is `M-12` / `Q-C`, a Product Owner data decision
    # that is still open; nothing here re-maps or removes it.
    "floor_assistant": [
        "patient.read", "patient.search",
        "facility.read",
        "symptom.read",
        "branch.read",
        "doctor.read",
        "schedule.read",
        "appointment.read", "appointment.check_in",
        "appointment.create_unscheduled",
        "queue.view", "queue.reorder", "queue.checkin", "queue.recover",
    ],
    "doctor_assistant": [
        "patient.read", "patient.search",
        "facility.read",
        "symptom.read",
        "branch.read",
        "doctor.read",
        "schedule.read",
        "appointment.read", "appointment.check_in",
        "queue.view", "queue.recover",
    ],
    "assistant": [
        "patient.read", "patient.search",
        "facility.read",
        # PO decision POB-30 (2026-12-13) — WPA-1 finding F-2.4.  The worklist and
        # the day view open on a branch, so an assistant reads the branch directory
        # for its own organization.  Nothing here reaches ``branch.manage``, and the
        # doctor assignment that confines the worklist is unchanged.
        "branch.read",
        # AMSDP-SYMPTOM-01: read-only, like the rest of the assistant matrix.
        "symptom.read",
        # WPA-1 finding F-5: the worklist and the booking screen resolve the
        # assigned doctor's record through the same five directory reads the
        # front desk uses, so an assistant needs the read as much as a
        # receptionist does.  It grants nothing over a doctor's schedule,
        # appointments or queue — those stay scoped by ``assigned_doctor_ids``.
        "doctor.read",
        "appointment.read", "queue.view",
        # AMSDP-APPT-OWNER-DECISIONS-01 (Q3): an assistant may check in patients
        # for the doctor(s) they are assigned to, and for nobody else.  The
        # assignment check is enforced by the check-in routes, not by this list.
        "appointment.check_in",
    ],
}

#: Reads that are deliberately **open to every authenticated principal**, and why
#: (``WPA-1`` finding `F-5`, ``VS-01`` criterion 1).
#:
#: `F-5` recorded two kinds of route whose missing capability was "documented
#: intent" — a documentation fallback, it argued, is not an authorization
#: decision.  The doctor directory reads became a capability (``doctor.read``);
#: these two are the ones that are **deliberately** capability-free, so the next
#: reader does not have to reconstruct the reasoning from a docstring:
#:
#: * the effective announcement configuration for a doctor name, at organization
#:   scope (``WPA-1`` row 46) and at branch scope (row 49), in
#:   ``organization/doctor_name_announcement.py``.
#:
#: Why open: the payload is *display configuration* — whether a doctor's name is
#: announced — and when the tenant has set nothing it resolves to a documented
#: platform default, which is the point of the endpoint.  It carries no patient,
#: clinical or staff-contact data.  The read is scoped to the path organization
#: (and branch), so a foreign one is a non-disclosing 404 (``.clinerules`` §3),
#: and the value is written only under ``org.manage``: the read is the display
#: half of an administrative setting, not an administrative act.  No page in this
#: frontend calls either route today (checked against ``frontend/``), so there is
#: nothing to keep working and nothing to break — the honest encoding of "open on
#: purpose" is the absence of a capability plus this note.  Declaring nothing
#: *is* the decision; this constant is where it is written down, and
#: ``tests/test_doctor_read_authorization.py`` pins that these are the only two.
OPEN_BY_DECISION: dict[str, str] = {
    "/api/v1/orgs/{org_id}/doctor-name-announcement-config":
        "effective announcement policy at organization scope; display "
        "configuration with a documented platform default (WPA-1 row 46)",
    ("/api/v1/orgs/{org_id}/branches/{branch_id}"
     "/doctor-name-announcement-config"):
        "the same policy resolved for one branch (WPA-1 row 49)",
}

#: Reads that are **deliberately decided by scope, not by capability** - class
#: ``S`` in the ``WPA-1`` inventory, confirmed by the Product Owner (``POB-31``,
#: 2026-12-13, ``WPA-1`` finding ``F-2.2``).
#:
#: ``F-2.2`` recorded that the two dashboard aggregates (``WPA-1`` rows 135 and
#: 136) carried no capability and rested on a docstring plus BR 7.4-7.5.  The
#: Product Owner confirmed the design rather than gating it: *"every role sees
#: its own scoped dashboard"* **is** the decision, and the mechanism is the
#: token-derived scope in ``appointment/dashboard.py``.  ``_scoped_branch``
#: narrows a branch-scoped caller to its own branch even when the query names
#: none, and ``_doctor_ids`` confines a doctor to their own day and an assistant
#: to the day of the doctor(s) they are assigned to.
#:
#: Why not a capability: a capability says *who may ask*, and here that is every
#: role; the boundary that matters is *what the answer may contain*, which no
#: role matrix can express.  A ``dashboard.read`` granted to all six roles would
#: add a check that can never refuse anyone - the shape ``F-5`` argued against.
#: Recording the classification here means the next reader does not reconstruct
#: it from a docstring, and ``tests/test_dashboard_scope_classification.py``
#: pins that these are the only two routes classified this way.
SCOPE_DECIDED_READS: dict[str, str] = {
    "/api/v1/dashboard/today":
        "day figures, confined by the token's branch and doctor scope "
        "(WPA-1 row 135; BR 7.4-7.5, POB-31)",
    "/api/v1/dashboard/period":
        "the same confinement for a date range (WPA-1 row 136; POB-31)",
}

#: Capabilities an administrator may grant to an individual staff member, over
#: and above their role (owner decisions Q1/Q4).
#:
#: Deliberately a closed, short list.  A grant can only *widen* authority that
#: already exists in the matrix, never invent a new kind of access, so nothing
#: here can hand out ``appointment.modify``, ``org.manage`` or ``audit.read``
#: to a role that was never meant to hold it.
DELEGABLE_CAPABILITIES: tuple[str, ...] = (
    # Q4: central-reception staff book into another branch of the same
    # organization.  Does not grant reads, cancellation or patient records
    # outside the branch — those stay ``branch_accessible`` decisions.
    "appointment.book_cross_branch",
    # Q1: accept an outside-session patient through the override workflow.
    "appointment.create_unscheduled",
    # Q3: check a patient in without any other modification authority.
    "appointment.check_in",
)

# PO-RBAC-05 / O-SaaS-8: Platform roles — distinct from tenant roles.
# Platform roles hold only platform.* capabilities; they do NOT automatically
# receive tenant business-data access.  A tenant org_admin is NOT a platform
# administrator by default.
PLATFORM_ROLES: dict[str, list[str]] = {
    "platform_admin": [
        # Full platform administration (tenant provisioning, platform operations).
        *PLATFORM_CAPABILITIES,
        # Platform-level audit read.
        "audit.read",
    ],
    "platform_ops": [
        # Platform operations: tenant support, incident response.
        "platform.cross_org",
        # Platform-level audit read.
        "audit.read",
    ],
    "platform_support": [
        # Limited platform support: read-only tenant access for support.
        "platform.cross_org",
        "audit.read",
    ],
}

# PO-RBAC-03: Role hierarchy for self-escalation prevention.
# Higher numbers = more privileged.  super_admin is the top tenant role.
# Platform roles are a separate authorization domain (not compared in hierarchy).
ROLE_HIERARCHY: dict[str, int] = {
    "assistant": 1,
    "floor_assistant": 1,
    "doctor_assistant": 1,
    "doctor": 2,
    "receptionist": 3,
    "branch_admin": 4,
    "org_admin": 5,
    "super_admin": 6,
}

#: Roles whose doctor-scope confinement applies (BR §7.4–§7.5, `POB-06`…`POB-08`).
#:
#: One tuple, several readers (`common.auth.AuthContext.can_access_doctor`,
#: ``doctor_scope``, the appointment / queue / directory routes).  A role in
#: this tuple never sees another doctor's records: its scope is the assigned
#: doctor(s) — for a ``floor_assistant``, the doctors operating on its floor.
DOCTOR_SCOPED_ROLES: tuple[str, ...] = (
    "doctor", "assistant", "floor_assistant", "doctor_assistant",
)

#: Roles that require a branch **and** a floor on their assignment (VS-05, §F.4).
FLOOR_SCOPED_ROLES: tuple[str, ...] = ("floor_assistant", "doctor_assistant")

#: Roles that require a branch on their assignment (VS-05, §F.4).
BRANCH_REQUIRED_ROLES: tuple[str, ...] = (
    "receptionist", "branch_admin", "floor_assistant", "doctor_assistant",
)


def role_level(role: str) -> int:
    """Return the privilege level of *role*, or 0 for unknown roles."""
    return ROLE_HIERARCHY.get(role, 0)


def can_grant_role(grantor_role: str, target_role: str) -> bool:
    """Return True if *grantor_role* may assign *target_role* to another user.

    A user cannot grant a role at or above their own level, except
    super_admin who can grant any role.
    """
    if grantor_role == "super_admin":
        return True
    return role_level(target_role) < role_level(grantor_role)


def check(resource: str, role: str) -> bool:
    """Return True if *role* has access to *resource*.

    Matching is exact, or by the ``<namespace>.*`` pattern a role holds
    (``patient.*`` grants ``patient.read``).  A bare ``"*"`` is deliberately
    **not** honoured: an unknown resource is denied for every role, including
    the platform administrator, whose capabilities are enumerated in
    :data:`PERMISSIONS` (owner decision Q-1).
    """
    perms = PERMISSIONS.get(role, [])
    return any(
        resource == p or (p.endswith("*") and resource.startswith(p[:-1]))
        for p in perms
    )

def check_granted(resource: str, role: str, granted=()) -> bool:
    """Return True if *role* — or an explicit grant held by this user — allows it.

    Owner decisions Q1/Q4 add staff-level capability grants on top of the role
    matrix (:class:`common.models.StaffCapabilityGrant`).  A grant can only
    *add* to what the role already holds, so this is the union of the two, never
    a replacement: revoking the grant restores exactly the role authority.
    """
    if check(resource, role):
        return True
    return resource in set(granted or ())
