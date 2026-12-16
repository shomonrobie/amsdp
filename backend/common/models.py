"""AMSDP Shared Data Model — Declarative SQLAlchemy models.

Covers all MVP entities.  Service ownership is indicated by the
``__service__`` attribute for cross-service clarity.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column, String, Integer, Float, Text, DateTime, Date, Boolean,
    ForeignKey, ForeignKeyConstraint, JSON, UniqueConstraint, Index,
    CheckConstraint, text,
)
from sqlalchemy.orm import relationship

from .database import Base


def _utcnow():
    return datetime.now(timezone.utc)


def _new_id():
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# Organization — service: organization
# ---------------------------------------------------------------------------

class Organization(Base):
    __tablename__ = "organizations"
    __service__ = "organization"

    id              = Column(String, primary_key=True, default=_new_id)
    name            = Column(String(200), nullable=False)
    code            = Column(String(50), nullable=False, unique=True)
    timezone        = Column(String(50), default="Asia/Dhaka")
    locale          = Column(String(10), default="bn")
    facility_type   = Column(String(50), default="hospital")
    address         = Column(Text, default="")
    config          = Column(JSON, default=dict)
    # VS-08 / Architecture V1.3.3 §I.7.3 (M-13): the organisation switch for
    # patient accounts and self-service.  A real authorisation column (default
    # off), never an editable ``config`` key; read on every patient request.
    patient_self_service_enabled = Column(
        Boolean, nullable=False, default=False, server_default=text("false"))
    status          = Column(String(20), default="active")
    created_at      = Column(DateTime(timezone=True), default=_utcnow)


class Branch(Base):
    __tablename__ = "branches"
    __service__ = "organization"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    name            = Column(String(200), nullable=False)
    code            = Column(String(50), nullable=False)
    address         = Column(Text, default="")
    phone           = Column(String(30))
    config          = Column(JSON, default=dict)
    status          = Column(String(20), default="active")
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    organization    = relationship("Organization", backref="branches")

    __table_args__ = (
        UniqueConstraint("organization_id", "code", name="uq_branch_org_code"),
    )


class OnboardingRequest(Base):
    """VS-03 — one self-service onboarding attempt, recognised by its key.

    The row *is* the idempotency record the slice's P10 asks for: the key, a
    hash of the payload it was first seen with, the outcome, and the identifiers
    of what provisioning produced.  Its ``idempotency_key`` is unique, so the
    database — not a pre-check and not a UI guard — is what makes a retried
    submission return the original result instead of creating a second tenant.

    The row is written **in the same transaction as the tenant it describes**
    (``organization/main.py::create_onboarding_request``).  A provisioning
    failure therefore rolls the record back with the half-built organization:
    there is no key that claims success for a tenant that does not exist, and no
    tenant without an owner.  ``response`` holds the exact body the first caller
    received, so a replay answers byte-for-byte what the original did.
    """

    __tablename__ = "onboarding_requests"
    __service__ = "organization"

    id                  = Column(String, primary_key=True, default=_new_id)
    #: Client-supplied, required, unique.  ``String(120)`` matches the route's
    #: own bound so a value the database cannot store is refused as a 422.
    idempotency_key     = Column(String(120), nullable=False, unique=True)
    #: SHA-256 of the canonical JSON payload.  Same key + different hash is the
    #: ``409`` P4 requires; the hash is never exposed to the caller.
    payload_hash        = Column(String(64), nullable=False)
    #: ``provisioned`` (the only stored outcome today) or ``failed``.
    outcome             = Column(String(20), nullable=False, default="provisioned")
    organization_id     = Column(String, ForeignKey("organizations.id"))
    first_branch_id     = Column(String, ForeignKey("branches.id"))
    admin_staff_user_id = Column(String, ForeignKey("staff_users.id"))
    response            = Column(JSON, default=dict)
    created_at          = Column(DateTime(timezone=True), default=_utcnow)
    completed_at        = Column(DateTime(timezone=True))

    organization        = relationship("Organization")
    first_branch        = relationship("Branch")
    admin_staff_user    = relationship("StaffUser")

    __table_args__ = (
        Index("idx_onboarding_created", "created_at"),
    )


# ---------------------------------------------------------------------------
# Facility hierarchy — service: organization
# ---------------------------------------------------------------------------
#
# AMSDP-FACILITY-DOCTOR-01.  A branch may describe its own physical structure:
#
#     branch ─┬─ floors      (optional)
#             ├─ departments (optional)
#             └─ rooms       (optional; may reference one floor, one department)
#
# The whole structure is **optional** — a single-room clinic needs none of it —
# so every consumer must read "no floor / no department" as *not recorded*,
# never as an error.  A room is the only level a schedule session and an
# appointment actually point at.
#
# Nothing here is ever deleted physically: ``status="inactive"`` retires a row,
# so schedules and appointments that reference it still resolve the location
# they were booked into.  Codes are unique per branch, not per organization,
# because two branches may both have a "Room 1".

class FacilityFloor(Base):
    __tablename__ = "facility_floors"
    __service__ = "organization"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id       = Column(String, ForeignKey("branches.id"), nullable=False)
    name            = Column(String(120), nullable=False)
    code            = Column(String(40), nullable=False)
    #: Building level ("2", "-1"); free-form because a branch may use "Ground".
    level           = Column(Integer)
    description     = Column(Text, default="")
    status          = Column(String(20), default="active")
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    branch          = relationship("Branch")

    __table_args__ = (
        UniqueConstraint("branch_id", "code", name="uq_floor_branch_code"),
        Index("idx_floor_branch", "branch_id"),
        Index("idx_floor_org", "organization_id"),
    )


class FacilityDepartment(Base):
    __tablename__ = "facility_departments"
    __service__ = "organization"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id       = Column(String, ForeignKey("branches.id"), nullable=False)
    name            = Column(String(120), nullable=False)
    code            = Column(String(40), nullable=False)
    description     = Column(Text, default="")
    status          = Column(String(20), default="active")
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    branch          = relationship("Branch")

    __table_args__ = (
        UniqueConstraint("branch_id", "code", name="uq_department_branch_code"),
        Index("idx_department_branch", "branch_id"),
        Index("idx_department_org", "organization_id"),
    )


class FacilityRoom(Base):
    __tablename__ = "facility_rooms"
    __service__ = "organization"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id       = Column(String, ForeignKey("branches.id"), nullable=False)
    #: Both optional: a room may exist before the building is modelled.
    floor_id        = Column(String, ForeignKey("facility_floors.id"))
    department_id   = Column(String, ForeignKey("facility_departments.id"))
    name            = Column(String(120), nullable=False)
    code            = Column(String(40), nullable=False)
    #: consultation | procedure | ward | diagnostic | other
    room_type       = Column(String(30), default="consultation")
    capacity        = Column(Integer)
    description     = Column(Text, default="")
    status          = Column(String(20), default="active")
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    branch          = relationship("Branch")
    floor           = relationship("FacilityFloor")
    department      = relationship("FacilityDepartment")

    __table_args__ = (
        UniqueConstraint("branch_id", "code", name="uq_room_branch_code"),
        Index("idx_room_branch", "branch_id"),
        Index("idx_room_floor", "floor_id"),
        Index("idx_room_department", "department_id"),
        Index("idx_room_org", "organization_id"),
    )


class Specialty(Base):
    """Organization-owned speciality catalogue (structured doctor specialities).

    Free text on ``doctors.speciality`` is kept for display and for the legacy
    search filter, but a doctor's *structured* specialities are rows here — so
    "Cardiology" cannot be entered as "Cardiology ", "cardiology" and
    "Cardiologist" three times.
    """
    __tablename__ = "specialties"
    __service__ = "organization"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    code            = Column(String(50), nullable=False)
    name_en         = Column(String(120), nullable=False)
    name_bn         = Column(String(120), default="")
    sort_order      = Column(Integer, default=0)
    status          = Column(String(20), default="active")
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    __table_args__ = (
        UniqueConstraint("organization_id", "code", name="uq_specialty_org_code"),
        Index("idx_specialty_org", "organization_id"),
    )


# ---------------------------------------------------------------------------
# Staff / Identity — service: identity
# ---------------------------------------------------------------------------

class StaffUser(Base):
    __tablename__ = "staff_users"
    __service__ = "identity"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id       = Column(String, ForeignKey("branches.id"))
    doctor_id       = Column(String, ForeignKey("doctors.id"))
    username        = Column(String(100), nullable=False, unique=True)
    password_hash   = Column(String(255), nullable=False)
    display_name    = Column(String(200), nullable=False)
    role            = Column(String(30), nullable=False)
    email           = Column(String(200))
    mobile          = Column(String(30))
    locale          = Column(String(10), default="en")
    status          = Column(String(20), default="active")
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    organization    = relationship("Organization")
    branch          = relationship("Branch")
    doctor          = relationship("Doctor")

    __table_args__ = (
        Index("idx_staff_org", "organization_id"),
        Index("idx_staff_role", "role"),
    )


# ---------------------------------------------------------------------------
# Staff–Doctor assignments — service: identity
# ---------------------------------------------------------------------------
# PO-RBAC-01: An assistant may be assigned to multiple doctors within the same
# organization.  Doctor access is based on explicit assignment, not on
# organization membership alone.  The legacy ``StaffUser.doctor_id`` column is
# preserved as a compatibility field; new code consults this table instead.
# ---------------------------------------------------------------------------


class StaffDoctorAssignment(Base):
    """Explicit assignment of a staff member (assistant/doctor) to a doctor.

    A staff member may be assigned to multiple doctors, all within the same
    organization.  Only ``status = "active"`` assignments grant access.
    """

    __tablename__ = "staff_doctor_assignments"
    __service__ = "identity"

    id                = Column(String, primary_key=True, default=_new_id)
    staff_user_id     = Column(String, ForeignKey("staff_users.id"), nullable=False)
    doctor_id         = Column(String, ForeignKey("doctors.id"), nullable=False)
    organization_id   = Column(String, ForeignKey("organizations.id"), nullable=False)
    status            = Column(String(20), default="active", nullable=False)
    created_at        = Column(DateTime(timezone=True), default=_utcnow)

    staff_user        = relationship("StaffUser")
    doctor            = relationship("Doctor")
    organization      = relationship("Organization")

    __table_args__ = (
        UniqueConstraint(
            "staff_user_id", "doctor_id", name="uq_staff_doctor_assignment"),
        Index("idx_staff_doctor_assignment_staff", "staff_user_id"),
        Index("idx_staff_doctor_assignment_doctor", "doctor_id"),
        Index("idx_staff_doctor_assignment_org", "organization_id"),
    )


# ---------------------------------------------------------------------------
# Staff capability grants — service: identity (owner decisions Q1/Q4)
# ---------------------------------------------------------------------------
# Q4 requires a permission that an administrator grants deliberately and revokes
# independently of the ordinary role ("central reception may book across
# branches").  The platform's authority model is a role matrix, which cannot
# express "this one receptionist, for now" — so this table adds exactly that and
# nothing more: a named capability from ``common.permissions``, optionally
# limited to one branch, held by one staff member, with its own audit trail.
#
# It is deliberately *not* an entitlement system: capabilities are validated
# against the permission catalogue, only :data:`common.permissions.DELEGABLE_CAPABILITIES`
# may be granted, and a grant only ever widens what the role matrix already
# allows.  Nothing here can grant ``appointment.modify`` to a doctor.
# ---------------------------------------------------------------------------


class StaffCapabilityGrant(Base):
    """One explicitly granted capability, optionally scoped to a branch.

    ``status`` is ``active`` or ``revoked``; revoked rows are kept so the trail
    of who held what, and when it was taken away, remains readable.  Only
    ``active`` rows are consulted at authorization time.
    """

    __tablename__ = "staff_capability_grants"
    __service__ = "identity"

    id                = Column(String, primary_key=True, default=_new_id)
    organization_id   = Column(String, ForeignKey("organizations.id"), nullable=False)
    staff_user_id     = Column(String, ForeignKey("staff_users.id"), nullable=False)
    #: A capability name from ``common.permissions.DELEGABLE_CAPABILITIES``.
    capability        = Column(String(60), nullable=False)
    #: ``None`` means every branch of the organization; otherwise one branch.
    branch_id         = Column(String, ForeignKey("branches.id"))
    status            = Column(String(20), default="active", nullable=False)
    granted_by        = Column(String)
    granted_at        = Column(DateTime(timezone=True), default=_utcnow)
    revoked_by        = Column(String)
    revoked_at        = Column(DateTime(timezone=True))
    reason            = Column(String(200), default="")

    staff_user        = relationship("StaffUser")

    __table_args__ = (
        UniqueConstraint("staff_user_id", "capability", "branch_id",
                         name="uq_staff_capability_grant"),
        # PostgreSQL treats NULLs as distinct, so the constraint above does not
        # stop a second organization-wide grant of the same capability.  This
        # partial index does.
        Index("uq_staff_capability_grant_orgwide", "staff_user_id", "capability",
              unique=True, postgresql_where=text("branch_id IS NULL")),
        Index("idx_staff_capability_staff", "staff_user_id"),
        Index("idx_staff_capability_org", "organization_id"),
    )


# ---------------------------------------------------------------------------
# Staff memberships — service: identity (VS-03, POB-21)
# ---------------------------------------------------------------------------
# Architecture §G: a person *belongs* to an organization through a membership,
# and the person may hold work memberships in several organizations while being
# the **administrator of at most one**.  `POB-21` settles which roles count as
# "managed" (`org_admin`, `amsdp_admin`) and expressly excludes `branch_admin`,
# so a branch administrator is a work membership and the rule does not apply.
#
# VS-03 writes exactly one row here — the first Org Admin of a freshly
# provisioned organization — because that is what "the tenant has an owner" has
# to mean in the schema rather than in a paragraph.  VS-04 builds invitations
# and effective-dated role assignments on the same table.
#
# The rule is enforced by the **partial unique index**, not by a service check:
# a second managed membership for a person is a constraint violation even if two
# requests race, and a *suspended* membership still holds the slot (an
# administrator who is suspended is not thereby free to administer elsewhere —
# architecture V1.2→V1.3 change log, `D-03`).  Only withdrawal (``withdrawn_at``)
# frees it, and withdrawal is an explicit, audited act.

class StaffMembership(Base):
    __tablename__ = "staff_memberships"
    __service__ = "identity"

    id              = Column(String, primary_key=True, default=_new_id)
    staff_user_id   = Column(String, ForeignKey("staff_users.id"), nullable=False)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    #: The membership's branch, when it is confined to one; ``None`` is
    #: organization-wide.  Scope is still derived server-side at request time —
    #: this column records the assignment, it never grants access by itself.
    branch_id       = Column(String, ForeignKey("branches.id"))
    #: The role this membership was created with.  Effective-dated changes live
    #: in VS-04's assignment table; this column is the membership's origin.
    role            = Column(String(30), nullable=False)
    #: POB-21: ``True`` for the roles that may administer an organization.
    managed         = Column(Boolean, default=False, nullable=False)
    status          = Column(String(20), default="active", nullable=False)
    created_at      = Column(DateTime(timezone=True), default=_utcnow)
    withdrawn_at    = Column(DateTime(timezone=True))

    staff_user      = relationship("StaffUser")
    organization    = relationship("Organization")
    branch          = relationship("Branch")

    __table_args__ = (
        UniqueConstraint("staff_user_id", "organization_id",
                         name="uq_staff_membership_person_org"),
        # POB-21 — one managed organization per person.  PostgreSQL ignores
        # NULLs in a plain unique constraint, and a boolean has no NULL here, so
        # the partial form is the one that expresses "at most one live managed
        # membership" exactly.
        Index("uq_staff_managed_membership", "staff_user_id", unique=True,
              postgresql_where=text("managed IS TRUE AND withdrawn_at IS NULL")),
        Index("idx_staff_membership_org", "organization_id"),
        Index("idx_staff_membership_staff", "staff_user_id"),
    )


# ---------------------------------------------------------------------------
# Staff invitations — service: identity (VS-04)
# ---------------------------------------------------------------------------
# VS-04 asks for staff to be added by invitation, while `P5` forbids inventing a
# delivery channel: until `GATE-MSG` passes, sending must fail **explicitly**,
# never fabricate a success.  The invitation is therefore recorded and its
# delivery is reported as unavailable, and the token is handed to an
# administrator to deliver by whatever means the clinic actually has.
#
# The token is never stored: only its SHA-256 is kept, in ``token_hash``, exactly
# as ``common.queue_tokens`` treats the queue's own tokens.  A single-use claim is
# an **atomic conditional update** (``pending`` → ``accepted``), so two
# simultaneous acceptances cannot both succeed, and expiry is enforced against
# ``expires_at`` at acceptance rather than by a background job that might not run.

class StaffInvitation(Base):
    __tablename__ = "staff_invitations"
    __service__ = "identity"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id       = Column(String, ForeignKey("branches.id"))
    username        = Column(String(100), nullable=False)
    display_name    = Column(String(200), nullable=False)
    role            = Column(String(30), nullable=False)
    #: VS-05: the scope the first assignment will carry for a floor-scoped or
    #: doctor-scoped role (`POB-06`…`POB-08`).  Nullable for every other role.
    floor_id        = Column(String, ForeignKey("facility_floors.id"))
    doctor_id       = Column(String, ForeignKey("doctors.id"))
    mobile          = Column(String(30))
    email           = Column(String(200))
    locale          = Column(String(10), default="bn")
    #: SHA-256 of the one-time token.  The raw token exists only in the response
    #: that issued it and in the administrator's hands.
    token_hash      = Column(String(64), nullable=False, unique=True)
    #: ``pending`` | ``accepted`` | ``expired`` | ``revoked``.
    status          = Column(String(20), default="pending", nullable=False)
    invited_by      = Column(String)
    created_at      = Column(DateTime(timezone=True), default=_utcnow)
    expires_at      = Column(DateTime(timezone=True), nullable=False)
    accepted_at     = Column(DateTime(timezone=True))
    accepted_staff_user_id = Column(String, ForeignKey("staff_users.id"))
    #: The delivery outcome this invitation was issued with.  ``channel_unavailable``
    #: is the only value the platform can honestly produce today (no GATE-MSG).
    delivery_status = Column(String(30), default="channel_unavailable", nullable=False)

    organization    = relationship("Organization")
    branch          = relationship("Branch")

    __table_args__ = (
        UniqueConstraint("organization_id", "username",
                         name="uq_staff_invitation_org_username"),
        Index("idx_staff_invitation_org", "organization_id"),
        Index("idx_staff_invitation_status", "status"),
    )


class StaffRoleAssignment(Base):
    """One effective-dated role tenure in one scope — the state machine.

    `VS-04` P4/P10 and `POB-10`: a change activates at its stated instant and
    **never early**, and "scheduled" is visibly different from "active".  The
    state is therefore not derived from the clock at read time — a read that
    silently promoted a row would make *early* impossible to prove — but settled
    by an explicit, idempotent step (``identity.staff_admin.settle_assignments``)
    that moves a row from ``scheduled`` to ``active`` only when its instant has
    arrived.

    **The one-operational-role rule is a partial unique index**,
    ``uq_staff_one_operational_role``, over ``(staff_user_id, organization_id)``
    for the row that currently occupies the slot.  It cannot be expressed over
    time (PostgreSQL needs `btree_gist` for an exclusion constraint, and this
    platform does not install extensions to enforce a business rule), so the slot
    is a stored fact and the index defends it: a second concurrent activation is a
    constraint violation, not a race a service check might lose.

    **History is append-only in its own table**
    (``staff_role_assignment_history``).  This table is the *current and planned*
    state, so its ``status`` and ``effective_to`` necessarily move when a tenure
    ends; every other column — the person, the organisation, the role, the scope,
    the branch, the doctor and ``effective_from`` — is written once and never
    rewritten, and every transition is a new history row.  That is what "retained
    history, corrections as new rows" (`POB-12`) means for a state machine: the
    *record of what happened* is append-only, not the projection that answers
    "who is on duty now".
    """

    __tablename__ = "staff_role_assignments"
    __service__ = "identity"

    id              = Column(String, primary_key=True, default=_new_id)
    staff_user_id   = Column(String, ForeignKey("staff_users.id"), nullable=False)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id       = Column(String, ForeignKey("branches.id"))
    #: ``organization`` | ``branch`` | ``floor`` | ``doctor`` — how the scope is read.
    scope_type      = Column(String(20), default="organization", nullable=False)
    doctor_id       = Column(String, ForeignKey("doctors.id"))
    #: VS-05 (`POB-06`…`POB-08`, Architecture V1.3.3 §F.4): the floor a
    #: ``floor_assistant`` / ``doctor_assistant`` tenure is confined to.  It
    #: must belong to ``branch_id``; ``common.auth`` derives a floor assistant's
    #: doctor scope from the active ``schedule_sessions`` on it.  Nullable for
    #: every other role (a floor is optional for them).
    floor_id        = Column(String, ForeignKey("facility_floors.id"))
    role            = Column(String(30), nullable=False)
    effective_from  = Column(DateTime(timezone=True), nullable=False)
    effective_to    = Column(DateTime(timezone=True))
    #: ``scheduled`` | ``active`` | ``ended`` | ``cancelled``.
    status          = Column(String(20), default="scheduled", nullable=False)
    #: True for exactly one row per (staff, organization) — the slot the partial
    #: unique index defends.
    occupies_slot   = Column(Boolean, default=False, nullable=False)
    superseded_by   = Column(String)
    created_by      = Column(String)
    created_at      = Column(DateTime(timezone=True), default=_utcnow)
    reason          = Column(String(200), default="")

    staff_user      = relationship("StaffUser")
    organization    = relationship("Organization")
    branch          = relationship("Branch")

    __table_args__ = (
        Index("uq_staff_one_operational_role", "staff_user_id", "organization_id",
              unique=True, postgresql_where=text("occupies_slot IS TRUE")),
        Index("idx_staff_assignment_staff", "staff_user_id"),
        Index("idx_staff_assignment_org", "organization_id"),
        Index("idx_staff_assignment_due", "status", "effective_from"),
        CheckConstraint("effective_to IS NULL OR effective_to > effective_from",
                        name="ck_staff_assignment_window"),
    )


class StaffRoleAssignmentHistory(Base):
    """Append-only record of every role-assignment transition (VS-04, `POB-12`).

    One row per event — the assignment was created, activated, ended or
    cancelled.  Rows are never updated and never deleted, so a reviewer can
    compare the table before and after a change and find the earlier rows
    byte-identical; a correction is a new row, never an edit.

    Deliberately denormalised: it carries the role, branch and window as they
    were at the moment of the event, so the record survives even if the state
    machine's row later moves.
    """

    __tablename__ = "staff_role_assignment_history"
    __service__ = "identity"

    id              = Column(String, primary_key=True, default=_new_id)
    assignment_id   = Column(String, ForeignKey("staff_role_assignments.id"),
                             nullable=False)
    staff_user_id   = Column(String, ForeignKey("staff_users.id"), nullable=False)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id       = Column(String, ForeignKey("branches.id"))
    role            = Column(String(30), nullable=False)
    #: ``created`` | ``activated`` | ``ended`` | ``cancelled``.
    action          = Column(String(20), nullable=False)
    effective_from  = Column(DateTime(timezone=True), nullable=False)
    effective_to    = Column(DateTime(timezone=True))
    actor_id        = Column(String)
    reason          = Column(String(200), default="")
    recorded_at     = Column(DateTime(timezone=True), default=_utcnow)

    __table_args__ = (
        Index("idx_staff_assignment_history_assignment", "assignment_id"),
        Index("idx_staff_assignment_history_staff", "staff_user_id"),
    )



# ---------------------------------------------------------------------------
# Login attempts — service: identity (durable login throttle)
# ---------------------------------------------------------------------------

class LoginAttempt(Base):
    """One recorded login attempt, shared by every worker and replica.

    Sequence 4 finding SEQ4-THROTTLE-D1: the limiter's state lived in a
    module-level dict inside ``identity/main.py``, so N uvicorn workers (or N
    replicas) each handed out the full allowance to the same attacker, and a
    restart cleared every bucket.  The counters live here instead — in the same
    PostgreSQL instance the services already use — so the window is shared,
    durable and survives a restart, with no new infrastructure.

    These rows are **operational** data, not audit data: the limiter prunes
    attempts that fell out of the window and a successful login deletes the
    bucket.  The append-only security trail of *denials* is ``audit_events``
    (``.clinerules`` §3) and is never touched by this table.

    Only the client IP and the (length-capped, case-folded) username are stored:
    never a password, a token, or a request body.
    """
    __tablename__ = "login_attempts"
    __service__ = "identity"

    id           = Column(String, primary_key=True, default=_new_id)
    client_ip    = Column(String(45), nullable=False)      # wide enough for IPv6
    username     = Column(String(120), nullable=False)
    attempted_at = Column(DateTime(timezone=True), nullable=False,
                          default=_utcnow)

    __table_args__ = (
        # Covers the per-bucket window count (the hot path).
        Index("idx_login_attempts_key", "client_ip", "username", "attempted_at"),
        # Covers the global prune of expired buckets.
        Index("idx_login_attempts_time", "attempted_at"),
    )


# ---------------------------------------------------------------------------
# Doctor — service: doctor
# ---------------------------------------------------------------------------

class Doctor(Base):
    __tablename__ = "doctors"
    __service__ = "doctor"

    id                  = Column(String, primary_key=True, default=_new_id)
    organization_id     = Column(String, ForeignKey("organizations.id"), nullable=False)
    name                = Column(String(200), nullable=False)
    #: Canonical national form (``01XXXXXXXXX``) — see ``common/phone.py``.
    mobile              = Column(String(30), nullable=False)
    #: Display copy of the structured specialities (see ``doctor_specialties``).
    speciality          = Column(String(100), default="")
    qualification       = Column(String(200), default="")
    #: BMDC registration number.  Required for *activation* when the
    #: organization's registration policy says so (default: required) — an
    #: unregistered doctor may be recorded, but never made schedulable.
    registration_number = Column(String(100))
    #: unverified | pending_verification | verified | rejected
    #: Kept separate from ``status`` on purpose: *registration* state and
    #: *employment* state are different questions, and a rejected registration
    #: must not silently read as "inactive doctor".
    bmdc_verification_status = Column(String(30), default="unverified")
    bmdc_verified_at    = Column(DateTime(timezone=True))
    #: Profile photograph, stored inline as base64 with its declared MIME type.
    #: No object store exists in this deployment and adding one is out of scope;
    #: the size cap lives in the service (300 KB decoded), and the API emits a
    #: dedicated ``GET .../photo`` route rather than shipping bytes in the list.
    photo_mime          = Column(String(40))
    photo_base64        = Column(Text)
    photo_updated_at    = Column(DateTime(timezone=True))
    consultation_fee    = Column(Float)
    locale              = Column(String(10), default="bn")
    status              = Column(String(20), default="active")
    created_at          = Column(DateTime(timezone=True), default=_utcnow)

    organization        = relationship("Organization")

    __table_args__ = (
        Index("idx_doctor_org", "organization_id"),
        Index("idx_doctor_org_mobile", "organization_id", "mobile"),
    )


class DoctorSpecialty(Base):
    """A doctor's structured speciality (many per doctor)."""
    __tablename__ = "doctor_specialties"
    __service__ = "doctor"

    id          = Column(String, primary_key=True, default=_new_id)
    doctor_id   = Column(String, ForeignKey("doctors.id"), nullable=False)
    specialty_id = Column(String, ForeignKey("specialties.id"), nullable=False)
    created_at  = Column(DateTime(timezone=True), default=_utcnow)

    doctor      = relationship("Doctor", backref="specialty_links")
    specialty   = relationship("Specialty")

    __table_args__ = (
        UniqueConstraint("doctor_id", "specialty_id", name="uq_doctor_specialty"),
        Index("idx_doctor_specialty_doctor", "doctor_id"),
    )


class DoctorBranch(Base):
    """A doctor's assignment to a branch, with its own chamber and status.

    ``(doctor_id, branch_id)`` is unique — a doctor is assigned to a branch at
    most once.  ``is_primary`` marks the default branch for new bookings; the
    partial unique index below (mirrored in the migration) makes "exactly one
    primary per doctor" a database fact rather than a convention.
    """
    __tablename__ = "doctor_branches"
    __service__ = "doctor"

    id          = Column(String, primary_key=True, default=_new_id)
    doctor_id   = Column(String, ForeignKey("doctors.id"), nullable=False)
    branch_id   = Column(String, ForeignKey("branches.id"), nullable=False)
    #: The doctor's default chamber at this branch, when one is known.
    room_id     = Column(String, ForeignKey("facility_rooms.id"))
    #: Per-branch fee override; ``NULL`` means "use ``doctors.consultation_fee``".
    consultation_fee_override = Column(Float)
    is_primary  = Column(Boolean, default=False, nullable=False)
    status      = Column(String(20), default="active")
    created_at  = Column(DateTime(timezone=True), default=_utcnow)

    doctor      = relationship("Doctor", backref="branch_assignments")
    branch      = relationship("Branch")
    room        = relationship("FacilityRoom")

    __table_args__ = (
        UniqueConstraint("doctor_id", "branch_id", name="uq_doctor_branch"),
        Index("idx_doctor_branch_branch", "branch_id"),
        Index("uq_doctor_one_primary", "doctor_id", unique=True,
              postgresql_where=text("is_primary")),
    )



# ---------------------------------------------------------------------------
# Patient — service: patient
# ---------------------------------------------------------------------------

class Patient(Base):
    __tablename__ = "patients"
    __service__ = "patient"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    name            = Column(String(200), nullable=False)
    mobile          = Column(String(30), nullable=False)
    date_of_birth   = Column(String(20))
    # Reported age (years) used only when DOB is not disclosed; never used to
    # fabricate a DOB. DOB remains the authoritative age source when present.
    age             = Column(Integer)
    sex             = Column(String(10))
    address         = Column(Text)
    national_id     = Column(String(50))
    status          = Column(String(20), default="active")
    merged_into     = Column(String)
    merge_reason    = Column(String)
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    organization    = relationship("Organization")

    __table_args__ = (
        Index("idx_patient_org", "organization_id"),
        Index("idx_patient_org_mobile", "organization_id", "mobile"),
        # M-13: target of patient_accounts' composite tenant FK.
        UniqueConstraint("organization_id", "id", name="uq_patients_org_id"),
    )


class PatientAccount(Base):
    """VS-08 patient principal — separate from every staff principal.

    Architecture V1.3.3 §I.7.2/§I.7.6.  One account per patient record per
    organisation (partial unique index) and one account per canonical mobile
    per organisation.  ``patient_id`` is NULL until linkage is resolved; an
    ``active`` row is impossible without a verified mobile, a linked patient
    record and the linkage confirmation timestamp (``ck_patient_active_requires_link``).
    """
    __tablename__ = "patient_accounts"
    __service__ = "patient"

    id = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    patient_id = Column(String)
    identifier_kind = Column(String(20), nullable=False, default="mobile",
                             server_default=text("'mobile'"))
    identifier_normalised = Column(String(40), nullable=False)
    password_hash = Column(Text, nullable=False)
    contact_verified_at = Column(DateTime(timezone=True))
    patient_link_confirmed_at = Column(DateTime(timezone=True))
    patient_link_source = Column(String(40))
    status = Column(String(32), nullable=False,
                    default="pending_verification",
                    server_default=text("'pending_verification'"))
    token_version = Column(Integer, nullable=False, default=1,
                           server_default=text("1"))
    created_at = Column(DateTime(timezone=True), server_default=text("now()"))
    last_login_at = Column(DateTime(timezone=True))
    disabled_at = Column(DateTime(timezone=True))
    disabled_by = Column(String)
    last_link_attempt_at = Column(DateTime(timezone=True))

    organization = relationship("Organization")
    # The composite FK shares organization_id with the organization relationship;
    # mark the overlap so SQLAlchemy does not warn about both writing that column.
    patient = relationship("Patient", overlaps="organization")

    __table_args__ = (
        ForeignKeyConstraint(
            ["organization_id", "patient_id"],
            ["patients.organization_id", "patients.id"],
            name="fk_patient_accounts_org_patient", ondelete="RESTRICT"),
        UniqueConstraint("organization_id", "identifier_kind",
                         "identifier_normalised",
                         name="uq_patient_accounts_identifier"),
        CheckConstraint("identifier_kind = 'mobile'",
                        name="ck_patient_identifier_kind"),
        CheckConstraint(
            "(patient_id IS NULL AND patient_link_confirmed_at IS NULL "
            "AND patient_link_source IS NULL) OR (patient_id IS NOT NULL "
            "AND patient_link_confirmed_at IS NOT NULL "
            "AND patient_link_source IS NOT NULL)",
            name="ck_patient_link_facts_together"),
        CheckConstraint(
            "status <> 'active' OR (contact_verified_at IS NOT NULL "
            "AND patient_id IS NOT NULL "
            "AND patient_link_confirmed_at IS NOT NULL)",
            name="ck_patient_active_requires_link"),
        CheckConstraint(
            "status IN ('pending_verification','pending_patient_link',"
            "'active','disabled','locked')",
            name="ck_patient_status"),
        Index("uq_patient_accounts_patient", "organization_id", "patient_id",
              unique=True, postgresql_where=text("patient_id IS NOT NULL")),
        Index("idx_patient_accounts_org", "organization_id"),
    )


# ---------------------------------------------------------------------------
# Schedule — service: scheduling
# ---------------------------------------------------------------------------

class Schedule(Base):
    __tablename__ = "schedules"
    __service__ = "scheduling"

    id                  = Column(String, primary_key=True, default=_new_id)
    doctor_id           = Column(String, ForeignKey("doctors.id"), nullable=False)
    organization_id     = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id           = Column(String, ForeignKey("branches.id"), nullable=False)
    appointment_model   = Column(String(30), default="time_slot")
    effective_from      = Column(Date)
    effective_to        = Column(Date)
    slot_templates      = Column(JSON, default=list)
    status              = Column(String(20), default="active")
    created_at          = Column(DateTime(timezone=True), default=_utcnow)

    doctor              = relationship("Doctor")
    organization        = relationship("Organization")
    branch              = relationship("Branch")

    __table_args__ = (
        Index("idx_schedule_doctor", "doctor_id"),
        Index("idx_schedule_org", "organization_id"),
    )


class ScheduleSession(Base):
    """One recurring clinic session of a schedule, with its chamber.

    AMSDP-FACILITY-DOCTOR-01.  ``Schedule.slot_templates`` describes *when* a
    doctor is available, but it cannot say *where* — so a doctor working two
    branches, or two rooms in one branch, could not be modelled and the
    09:00–13:00 Monday slot could be assigned to two rooms at once.

    A session is the authoritative row: ``(schedule, day_of_week, start_time)``
    is unique, and the migration adds two partial unique indexes so that the
    same room — and the same doctor — cannot hold two *active* sessions that
    start at the same minute on the same weekday.  Partial overlaps are refused
    by the service inside a transaction that locks the room row, because an
    EXCLUDE constraint would need the ``btree_gist`` extension, which this
    deployment does not have.

    ``Schedule.slot_templates`` is kept as the derived projection of the active
    sessions (the appointment calendar reads it), so existing behaviour is
    unchanged for schedules that never use sessions.
    """
    __tablename__ = "schedule_sessions"
    __service__ = "scheduling"

    id                    = Column(String, primary_key=True, default=_new_id)
    organization_id       = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id             = Column(String, ForeignKey("branches.id"), nullable=False)
    schedule_id           = Column(String, ForeignKey("schedules.id"), nullable=False)
    doctor_id             = Column(String, ForeignKey("doctors.id"), nullable=False)
    #: 0 = Monday … 6 = Sunday (the same convention as ``slot_templates``).
    day_of_week           = Column(Integer, nullable=False)
    start_time            = Column(String(5), nullable=False)   # HH:MM
    end_time              = Column(String(5), nullable=False)   # HH:MM
    floor_id              = Column(String, ForeignKey("facility_floors.id"))
    department_id         = Column(String, ForeignKey("facility_departments.id"))
    room_id               = Column(String, ForeignKey("facility_rooms.id"))
    slot_duration_minutes = Column(Integer, default=15)
    max_patients          = Column(Integer, default=1)
    effective_from        = Column(Date)
    effective_to          = Column(Date)
    status                = Column(String(20), default="active")
    created_at            = Column(DateTime(timezone=True), default=_utcnow)
    updated_at            = Column(DateTime(timezone=True), default=_utcnow,
                                   onupdate=_utcnow)

    schedule              = relationship("Schedule")
    doctor                = relationship("Doctor")
    branch                = relationship("Branch")
    floor                 = relationship("FacilityFloor")
    department            = relationship("FacilityDepartment")
    room                  = relationship("FacilityRoom")

    __table_args__ = (
        UniqueConstraint("schedule_id", "day_of_week", "start_time",
                         name="uq_session_schedule_slot"),
        Index("idx_session_schedule", "schedule_id"),
        Index("idx_session_room", "room_id"),
        Index("idx_session_doctor", "doctor_id"),
        Index("idx_session_org", "organization_id"),
        # Deterministic double-booking guards (detail: migration docstring).
        Index("uq_session_room_start", "room_id", "day_of_week", "start_time",
              unique=True, postgresql_where=text(
                  "room_id IS NOT NULL AND status = 'active'")),
        Index("uq_session_doctor_start", "doctor_id", "day_of_week", "start_time",
              unique=True, postgresql_where=text("status = 'active'")),
    )




class ScheduleBlock(Base):
    """One blocked period of a doctor's availability — BR §15 / MP-16.

    BR §15 names "breaks and unavailable periods" and "blocked dates and
    periods" as part of schedule configuration, and the MVP acceptance requires
    that a blocked period cannot be booked.  Before this table there was no
    record, no route and no enforcement at all (gap-audit GAP-12 / F-20).

    Semantics, deliberately explicit because the rest of the system depends on
    them:

    * A block names a **date range** (``start_date`` … ``end_date``, inclusive;
      one day means ``start_date == end_date``) and optionally a **time window**
      inside each of those days.  ``start_time`` **and** ``end_time`` are both
      NULL for a whole-day block — the ordinary "doctor on leave" case.
    * A block belongs to one ``schedule`` row for provenance and scoping, but it
      is enforced at **doctor** granularity: a blocked doctor is unavailable,
      whichever of their schedules a booking would resolve to.  A block created
      against branch A therefore also covers branch B on the same day.  That is
      the safe direction, and it is what "the doctor is unavailable" means.
    * A block is never deleted.  Cancelling it sets ``status='cancelled'`` and
      keeps the row, like every other state change in AMSDP, so the audit trail
      and the record agree.

    ``end_date >= start_date`` is a database check as well as a service
    validation: an inverted range silently blocks nothing, which would be a
    false promise of unavailability.
    """

    __tablename__ = "schedule_blocks"
    __service__ = "scheduling"

    id                = Column(String, primary_key=True, default=_new_id)
    organization_id   = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id         = Column(String, ForeignKey("branches.id"), nullable=False)
    schedule_id       = Column(String, ForeignKey("schedules.id"), nullable=False)
    doctor_id         = Column(String, ForeignKey("doctors.id"), nullable=False)
    start_date        = Column(Date, nullable=False)
    end_date          = Column(Date, nullable=False)
    start_time        = Column(String(5))          # HH:MM; NULL => whole day
    end_time          = Column(String(5))          # HH:MM; NULL => whole day
    reason            = Column(String(200), nullable=False)
    status            = Column(String(20), default="active")
    created_by        = Column(String)
    created_at        = Column(DateTime(timezone=True), default=_utcnow)
    cancelled_by      = Column(String)
    cancelled_at      = Column(DateTime(timezone=True))
    cancel_reason     = Column(String(200))

    schedule          = relationship("Schedule")
    doctor            = relationship("Doctor")
    branch            = relationship("Branch")

    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="ck_block_dates_ordered"),
        Index("idx_block_schedule", "schedule_id", "start_date"),
        Index("idx_block_doctor", "doctor_id", "start_date"),
        Index("idx_block_org", "organization_id"),
    )


# ---------------------------------------------------------------------------
# Schedule-change requests — service: scheduling (DR-WORK-04)
# ---------------------------------------------------------------------------

class ScheduleChangeRequest(Base):
    """A doctor's request to change their availability, and its review — DR-WORK-04.

    Why a separate table instead of a ``status`` on ``schedule_blocks``
    ---------------------------------------------------------------
    A block is an *enforced* fact: ``available-slots`` reads it and the booking
    guard refuses a booking inside it (BR §15, MP-16).  A pending request must
    change **nothing** — the doctor is still available until somebody decides.
    Putting ``pending`` on a block would mean every availability read and every
    booking guard learns about a workflow state, and one forgotten filter would
    make a doctor unavailable because they asked.  The two tables are therefore
    separate, and the link is one column: ``applied_block_id``.

    What a row records
    ------------------
    * **who asked** (``requested_by``, ``requested_at``) and **for whom**
      (``doctor_id``, taken from the schedule row, never from a body);
    * **what** — ``request_type`` plus the period: ``start_date`` …
      ``end_date`` inclusive, and optionally a ``start_time``/``end_time``
      window inside each of those days.  Both times are NULL for a whole day.
    * **why** — ``reason`` is mandatory, 3–200 characters, like a block's.
    * **the decision** — ``status`` plus ``decided_by``, ``decided_at`` and
      ``decision_reason``.  A rejection must state a reason; an approval may.
    * **the consequence** — ``impact_snapshot`` stores the count and the ids of
      the appointments the reviewer was shown (no patient identity, BR §41),
      and ``applied_block_id`` names the block approval created.

    Never deleted
    -------------
    ``withdrawn``, ``rejected`` and ``approved`` are terminal records, not
    deletes (``.clinerules`` §3).  A withdrawn or rejected request is part of
    the answer to "did this doctor ask, and what was said" — the same reason a
    cancelled block is kept.

    Conflict guarantees
    -------------------
    * ``ck_request_dates_ordered`` — an inverted range would block nothing while
      claiming to, so the database refuses it as well as the service;
    * ``ck_request_window_pair`` — half a window has no safe interpretation
      (the same refusal ``scheduling/blocks._window`` makes), so it is a check,
      not a convention;
    * ``uq_request_pending_duplicate`` — one *pending* row per
      (schedule, type, exact dates, exact window).  PostgreSQL treats NULLs as
      distinct in a unique index, so the two time columns are indexed through
      ``coalesce``; without that a whole-day duplicate would never conflict.
      A partial index, because decided rows must be allowed to repeat history.
    """

    __tablename__ = "schedule_change_requests"
    __service__ = "scheduling"

    id                = Column(String, primary_key=True, default=_new_id)
    organization_id   = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id         = Column(String, ForeignKey("branches.id"), nullable=False)
    schedule_id       = Column(String, ForeignKey("schedules.id"), nullable=False)
    doctor_id         = Column(String, ForeignKey("doctors.id"), nullable=False)
    #: planned_leave | sick_leave | adjusted_hours | schedule_change
    request_type      = Column(String(30), nullable=False)
    start_date        = Column(Date, nullable=False)
    end_date          = Column(Date, nullable=False)
    start_time        = Column(String(5))          # HH:MM; NULL => whole day
    end_time          = Column(String(5))          # HH:MM; NULL => whole day
    reason            = Column(String(200), nullable=False)
    #: pending | approved | rejected | withdrawn
    status            = Column(String(20), nullable=False, default="pending")
    requested_by      = Column(String, nullable=False)
    requested_at      = Column(DateTime(timezone=True), default=_utcnow)
    decided_by        = Column(String)
    decided_at        = Column(DateTime(timezone=True))
    decision_reason   = Column(String(200))
    #: The block approval created — the request's only effect (no ON DELETE:
    #: a block is never deleted either, so a cascading rule would be dead code
    #: that silently hides a future delete).
    applied_block_id  = Column(String, ForeignKey("schedule_blocks.id"))
    impact_snapshot   = Column(JSON, default=dict)
    created_at        = Column(DateTime(timezone=True), default=_utcnow)
    updated_at        = Column(DateTime(timezone=True), default=_utcnow,
                               onupdate=_utcnow)

    schedule          = relationship("Schedule")
    doctor            = relationship("Doctor")
    branch            = relationship("Branch")
    applied_block     = relationship("ScheduleBlock")

    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="ck_request_dates_ordered"),
        CheckConstraint("(start_time IS NULL) = (end_time IS NULL)",
                        name="ck_request_window_pair"),
        Index("idx_request_org", "organization_id"),
        Index("idx_request_branch_status", "branch_id", "status"),
        Index("idx_request_schedule_status", "schedule_id", "status"),
        Index("idx_request_doctor_start", "doctor_id", "start_date"),
        Index("uq_request_pending_duplicate", "schedule_id", "request_type",
              "start_date", "end_date",
              text("coalesce(start_time, '')"), text("coalesce(end_time, '')"),
              unique=True,
              postgresql_where=text("status = 'pending'"),
              # The scratch-SQLite suites build this metadata too, and without
              # the partial clause an SQLite unique index would span *every*
              # status — which would forbid the second honest request that
              # repeats an earlier rejected one.  Both dialects are partial.
              sqlite_where=text("status = 'pending'")),
    )


# ---------------------------------------------------------------------------
# Appointment — service: appointment
# ---------------------------------------------------------------------------

class Appointment(Base):
    __tablename__ = "appointments"
    __service__ = "appointment"

    id                    = Column(String, primary_key=True, default=_new_id)
    organization_id       = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id             = Column(String, ForeignKey("branches.id"), nullable=False)
    patient_id            = Column(String, ForeignKey("patients.id"), nullable=False)
    doctor_id             = Column(String, ForeignKey("doctors.id"), nullable=False)
    appointment_date      = Column(Date, nullable=False)
    start_time            = Column(String(10))
    serial_number         = Column(Integer)
    appointment_type      = Column(String(30), default="scheduled")
    booking_source        = Column(String(30), default="reception")
    status                = Column(String(30), default="BOOKED")
    status_history        = Column(JSON, default=list)
    token_number          = Column(String(50))
    notes                 = Column(Text)
    created_by            = Column(String)
    rescheduled_from      = Column(String)
    rescheduled_to        = Column(String)
    reschedule_reason     = Column(String)
    # --- Location provenance + snapshot (AMSDP-FACILITY-DOCTOR-01) -----------
    # Which session the booking resolved its chamber from.  Both are nullable
    # because appointments created before this feature existed have no session.
    session_id            = Column(String, ForeignKey("schedule_sessions.id"))
    schedule_id           = Column(String, ForeignKey("schedules.id"))
    # The chamber is *snapshotted at booking time*, deliberately denormalised:
    # a receptionist must be able to reprint yesterday's slip showing room 204
    # after the facility has been re-organised.  Live room data would rewrite
    # history.  ``*_id`` columns are kept for later joins/analytics only.
    floor_id              = Column(String, ForeignKey("facility_floors.id"))
    floor_name            = Column(String(120))
    department_id         = Column(String, ForeignKey("facility_departments.id"))
    department_name       = Column(String(120))
    room_id               = Column(String, ForeignKey("facility_rooms.id"))
    room_name             = Column(String(120))
    # --- Appointment type and staff override (AMSDP-APPT-OWNER-DECISIONS-01) --
    # ``appointment_type`` is the persisted distinction the owner decision Q1
    # asks for: ``scheduled`` (a published slot), ``walk_in`` (registered during
    # an active published session) or ``unscheduled`` (accepted through the
    # authorized override).  It is *never* inferred from a missing ``start_time``.
    # ``override_reason`` is required — and audited — for an ``unscheduled``
    # appointment, so the trail says why the published hours were bypassed.
    override_reason       = Column(String(200))
    # --- Controlled overbooking (BR §22, MP-13) -----------------------------
    # BR §22.6 requires normal capacity to be *distinguishable* from additional
    # capacity.  The seat number already runs past the published capacity when an
    # allowance was used, but a seat number alone cannot tell a reader whether
    # that was authorised — so the fact and the reason are stored on the row that
    # used them.  Both are additive: an appointment booked under normal capacity
    # keeps ``False``/``None`` and behaves exactly as it did before.
    is_overbook           = Column(Boolean, nullable=False, default=False,
                                   server_default=text("false"))
    overbook_reason       = Column(String(200))
    # --- Symptom onset, optional and recorded at booking (AMSDP-SYMPTOM-01) --
    # A closed vocabulary (``appointment/symptoms.ONSET_CODES``) instead of a
    # date: a patient at a reception desk routinely cannot name a day, and
    # forcing one would either block the booking or invent a fact.  ``None``
    # means "not recorded", which is different from ``UNKNOWN`` ("asked, could
    # not say").  The free short note is the receptionist's own wording.
    symptom_onset_code    = Column(String(30))
    symptom_onset_note    = Column(Text)
    # --- Expiring booking hold (VS-07) ---------------------------------------
    # An appointment in ``AWAITING_CONFIRMATION`` may carry the instant its hold
    # lapses.  Until then it occupies its seat like any active booking; once the
    # instant passes the hold no longer counts against capacity and the expiry
    # sweep moves the row to ``CANCELLED`` with ``hold_expired`` in its history.
    # Nullable and additive: every pre-existing appointment behaves as before,
    # and only a hold ever sets it (and a transition out of the hold clears it).
    hold_expires_at       = Column(DateTime(timezone=True))
    created_at            = Column(DateTime(timezone=True), default=_utcnow)

    organization          = relationship("Organization")
    branch                = relationship("Branch")
    patient               = relationship("Patient")
    doctor                = relationship("Doctor")
    session               = relationship("ScheduleSession")
    room                  = relationship("FacilityRoom")

    __table_args__ = (
        Index("idx_appt_doctor_date", "doctor_id", "appointment_date"),
        Index("idx_appt_patient", "patient_id"),
        Index("idx_appt_session", "session_id"),
        # VS-07: the expiry sweep reads (status, hold_expires_at) only.
        Index("idx_appt_hold_expiry", "status", "hold_expires_at"),
    )


# ---------------------------------------------------------------------------
# Slot allocations — service: appointment (owner decision Q2)
# ---------------------------------------------------------------------------
# Q2 asks for database-level capacity integrity that still supports capacity-N
# slots: a session may legitimately seat several patients at the same slot start,
# so a unique constraint on ``(doctor_id, slot_start)`` is wrong.  A seat is
# therefore *allocated*: one row per claimed place, uniquely numbered inside its
# slot.  ``UNIQUE (doctor_id, appointment_date, slot_key, seat_number)`` is the
# guarantee, and it holds even if the application's row lock is bypassed.
#
# ``slot_key`` is the slot window start (``HH:MM``) for a published slot, and the
# literal ``UNSCHEDULED`` for the staff override pool (Q1's outside-session
# workflow), whose capacity is the organization's daily limit.
#
# A row exists only while the appointment occupies a seat: the closing statuses
# (cancelled, no-show, completed, rescheduled, in consultation) release it, so
# the allocation table and the status-based capacity count always agree.
# ---------------------------------------------------------------------------

#: ``slot_key`` value for an outside-session (unscheduled) allocation.
UNSCHEDULED_SLOT_KEY = "UNSCHEDULED"


class SlotAllocation(Base):
    """One claimed seat in one slot window — the database capacity guarantee.

    See the module comment above.  Deliberately small: the operational fact is
    "this appointment holds seat *n* of this slot", and everything else
    (capacity, patient, time) is reachable from the appointment.
    """

    __tablename__ = "slot_allocations"
    __service__ = "appointment"

    id                = Column(String, primary_key=True, default=_new_id)
    organization_id   = Column(String, ForeignKey("organizations.id"), nullable=False)
    doctor_id         = Column(String, ForeignKey("doctors.id"), nullable=False)
    appointment_date  = Column(Date, nullable=False)
    #: Slot window start ``HH:MM``, or :data:`UNSCHEDULED_SLOT_KEY`.
    slot_key          = Column(String(20), nullable=False)
    slot_end          = Column(String(10))
    #: ``scheduled`` | ``walk_in`` | ``unscheduled`` — why the seat was claimed.
    kind              = Column(String(20), nullable=False, default="scheduled")
    seat_number       = Column(Integer, nullable=False)
    appointment_id    = Column(String, ForeignKey("appointments.id",
                                                  ondelete="CASCADE"),
                               nullable=False)
    created_at        = Column(DateTime(timezone=True), default=_utcnow)

    __table_args__ = (
        # The capacity guarantee: one seat number per slot, per doctor, per day.
        UniqueConstraint("doctor_id", "appointment_date", "slot_key", "seat_number",
                         name="uq_slot_allocation_seat"),
        # One live allocation per appointment — a double claim is a bug, not data.
        UniqueConstraint("appointment_id", name="uq_slot_allocation_appointment"),
        Index("idx_slot_allocation_lookup", "doctor_id", "appointment_date", "slot_key"),
        Index("idx_slot_allocation_org", "organization_id"),
    )


# ---------------------------------------------------------------------------
# Symptoms — service: appointment
# ---------------------------------------------------------------------------

class SymptomCatalog(Base):
    """Organization-owned catalogue of **patient-reported symptoms**.

    Scope is deliberately narrow, and the schema says so: an entry names
    something a patient can *report* ("মাথাব্যথা / headache", "কাশি / cough").
    It is not a diagnosis, a clinical finding, a disease or a triage rule —
    AMSDP never derives a condition from a selected symptom, and
    ``review_status`` exists precisely so an unreviewed entry cannot be
    presented as clinically validated.

    Bilingual by construction: ``name_bn`` is required for a displayable entry
    and both synonym lists carry the words a receptionist might actually type.

    ``specialty_hints`` is a **ranking hint only** — a list of speciality codes
    (``cardiology``, ``medicine``, …) copied from the organization's
    ``specialties.code`` values.  A cardiology booking may therefore show chest
    pain earlier, while every other symptom stays searchable and selectable.
    It is a soft tag, not a foreign key: speciality catalogues are per
    organization, and a hint must never make a symptom unselectable anywhere.

    The whole catalogue is returned to the booking UI in one response and
    searched in the browser (the same design as BanglaNameSense), so a
    keystroke never costs a request.
    """
    __tablename__ = "symptom_catalog"
    __service__ = "appointment"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    #: Stable identifier for this entry within the organization (``headache``).
    code            = Column(String(60), nullable=False)
    name_en         = Column(String(160), nullable=False)
    name_bn         = Column(String(160), default="")
    #: Recognised alternate wording, per script.  JSON lists of short strings.
    synonyms_en     = Column(JSON, default=list)
    synonyms_bn     = Column(JSON, default=list)
    #: Coarse classification for grouping and later analytics (not shown as a
    #: clinical category): general, neurological, respiratory, …
    category        = Column(String(60), default="general")
    #: Ranking hints (see the class docstring).  Never a filter.
    specialty_hints = Column(JSON, default=list)
    #: Where the wording came from, and how far it has been reviewed.
    source          = Column(String(300), default="")
    #: ``unreviewed`` | ``curated`` | ``clinically_reviewed``
    review_status   = Column(String(30), default="unreviewed")
    #: Ascending display/commonness order; a deterministic tie-break for search.
    sort_order      = Column(Integer, default=100)
    status          = Column(String(20), default="active")
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    __table_args__ = (
        UniqueConstraint("organization_id", "code", name="uq_symptom_org_code"),
        Index("idx_symptom_org", "organization_id"),
        Index("idx_symptom_org_status", "organization_id", "status"),
    )


class AppointmentSymptom(Base):
    """One symptom recorded against one appointment, as recorded at booking.

    The receptionist records two things that must stay distinguishable, so the
    table carries both shapes rather than collapsing them into a string:

    * ``kind='catalogue'`` — ``symptom_id`` references ``symptom_catalog``.
      ``name_en``/``name_bn`` are **snapshotted** at booking time, exactly like
      the chamber snapshot on ``appointments``: renaming or retiring a
      catalogue entry must never rewrite what was recorded for this visit.
    * ``kind='free_text'`` — ``symptom_id`` is NULL and ``text_reported`` holds
      the words the receptionist typed, because the complaint was not in the
      catalogue.  ``text_key`` is the case/whitespace-normalised form used for
      duplicate suppression only.

    Duplicates are prevented by two *partial* unique indexes, so the database —
    not only the service — refuses the same catalogue entry twice on one
    appointment, and the same free-text description twice::

        uq_appt_symptom_catalogue (appointment_id, symptom_id)
                                  WHERE symptom_id IS NOT NULL
        uq_appt_symptom_text      (appointment_id, text_key)
                                  WHERE symptom_id IS NULL AND text_key <> ''

    ``organization_id`` is written on every row (the tenant key is
    ``organization_id`` throughout AMSDP) even though it is derivable from the
    appointment: a cross-tenant read then fails closed on this table too, and
    the index makes that the cheap path.
    """
    __tablename__ = "appointment_symptoms"
    __service__ = "appointment"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    appointment_id  = Column(String, ForeignKey("appointments.id"), nullable=False)
    #: 'catalogue' | 'free_text' — never inferred at read time.
    kind            = Column(String(20), nullable=False)
    symptom_id      = Column(String, ForeignKey("symptom_catalog.id"))
    #: Snapshot of the catalogue entry (empty for free text).
    name_en         = Column(String(160), nullable=False, default="")
    name_bn         = Column(String(160), nullable=False, default="")
    #: What the receptionist typed (empty for catalogue entries).
    text_reported   = Column(Text, nullable=False, default="")
    text_key        = Column(String(300), nullable=False, default="")
    recorded_by     = Column(String)
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    symptom         = relationship("SymptomCatalog")

    __table_args__ = (
        CheckConstraint(
            "(kind = 'catalogue' AND symptom_id IS NOT NULL"
            " AND length(trim(text_reported)) = 0)"
            " OR (kind = 'free_text' AND symptom_id IS NULL"
            " AND length(trim(text_reported)) > 0)",
            name="ck_appt_symptom_shape"),
        Index("idx_appt_symptom_appt", "appointment_id"),
        Index("idx_appt_symptom_org", "organization_id"),
        Index("uq_appt_symptom_catalogue", "appointment_id", "symptom_id",
              unique=True, postgresql_where=text("symptom_id IS NOT NULL")),
        Index("uq_appt_symptom_text", "appointment_id", "text_key",
              unique=True,
              postgresql_where=text("symptom_id IS NULL AND text_key <> ''")),
    )


# ---------------------------------------------------------------------------
# Queue — service: queuing
# ---------------------------------------------------------------------------

class QueueEntry(Base):
    __tablename__ = "queue_entries"
    __service__ = "queuing"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id       = Column(String, ForeignKey("branches.id"), nullable=False)
    doctor_id       = Column(String, ForeignKey("doctors.id"), nullable=False)
    date            = Column(Date, nullable=False)
    position        = Column(Integer, nullable=False)
    token           = Column(String(50), nullable=False)
    patient_id      = Column(String, ForeignKey("patients.id"), nullable=False)
    appointment_id  = Column(String, ForeignKey("appointments.id"))
    entry_source    = Column(String(30), default="appointment")
    status          = Column(String(30), default="waiting")
    status_history  = Column(JSON, default=list)
    position_history = Column(JSON, default=list)
    notes           = Column(Text)
    added_by        = Column(String)
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    # MP-09 / BR §28 — facility-authorised priority, never clinical triage.
    #
    # ``priority_level`` is 0 (none) or 1 (priority).  It is deliberately **not**
    # a scale: BR §28.5 says AMSDP does not assess or triage clinical urgency, and
    # a numeric ladder would be an invitation to do exactly that.  A facility
    # either marks a patient as priority or it does not, and says why.
    #
    # The flag is *not* a second ordering authority.  Position stays the only
    # thing the queue is ordered by; assigning priority either leaves position
    # alone (`flag_only` policy) or moves the row with the same
    # ``position_history`` + ``queue.reposition`` trail a manual move writes
    # (`front_of_queue` policy).  Two orderings cannot disagree because there is
    # only one.
    #
    # ``priority_history`` is append-only like ``status_history``: an assignment
    # and its removal are both kept, with actor, reason and the position the row
    # held at the time, so the trail can answer "who jumped this patient, when,
    # and why" long after the flag has been cleared.
    priority_level   = Column(Integer, nullable=False, default=0,
                              server_default="0")
    priority_reason  = Column(String(200), default="")
    priority_set_at  = Column(DateTime(timezone=True))
    priority_set_by  = Column(String)
    priority_history = Column(JSON, default=list)

    organization    = relationship("Organization")
    branch          = relationship("Branch")
    doctor          = relationship("Doctor")
    patient         = relationship("Patient")
    appointment     = relationship("Appointment")

    __table_args__ = (
        Index("idx_queue_doctor_date", "doctor_id", "date"),
        Index("idx_queue_org", "organization_id"),
        # VS-10 P10: one active queue entry per appointment, enforced by the
        # database.  Terminal entries remain as history and do not block a later
        # legitimate active entry.
        Index("uq_queue_active_appointment", "organization_id", "appointment_id",
              unique=True, postgresql_where=text(
                  "appointment_id IS NOT NULL AND status IN "
                  "('waiting','called','in_consultation','skipped')")),
    )


class QueueSequence(Base):
    """Concurrency-safe per-(doctor,date) token/position sequence.

    Postgres atomic UPSERT on (doctor_id, date) guarantees unique daily
    sequence values even under concurrent bookings.
    """
    __tablename__ = "queue_sequences"
    __service__ = "queuing"

    doctor_id   = Column(String, ForeignKey("doctors.id"), primary_key=True)
    date        = Column(Date, primary_key=True)
    last_value  = Column(Integer, nullable=False, default=0)


class QueueAnnouncementDelivery(Base):
    """QUE-006 / W2 — one announcement *claim* per queue call event.

    The announcement is audible, so it can only be played by one terminal per
    call. This row is that coordination record and, at the same time, the
    persisted answer to "was this call actually announced?" (POD-4).

    Identity
    --------
    ``call_event_id`` is derived from ``QueueEntry.status_history`` by
    ``queuing.events`` — server-generated, stable across refreshes, distinct on
    a legitimate recall. Its UNIQUE constraint is what makes the claim atomic:
    the first terminal to insert wins, every later terminal is refused. This
    mirrors the existing notification outbox (``Notification.dedup_key``
    UNIQUE), not a new locking scheme.

    Lifecycle
    ---------
    ``requested`` -> ``completed`` | ``failed`` | ``blocked`` | ``interrupted``
                  | ``skipped_busy`` ; the loser of the claim writes a
    ``skipped_duplicate`` row of its own only by reporting the outcome on the
    winner's delivery, never by inserting a second claim.

    ``completed`` is written only after the *final* clip reported ``ended``;
    a started-but-unfinished announcement resolves ``interrupted``/``failed``.
    Rows are never deleted: they are the audit counterpart of the append-only
    ``audit_events`` record written for the same outcome. Retention therefore
    follows the audit trail's policy (Business Rules **§39.8**): kept until an
    approved retention policy says otherwise, and never purged automatically.

    Surviving the queue entry (O-MP33-7)
    ------------------------------------
    ``queue_entry_id`` is **nullable** and its foreign key is ``ON DELETE SET
    NULL``, so a delivery outlives the entry it announced: deleting the entry
    clears the reference instead of refusing the delete, and taking the history
    with it is never an option. A NULL therefore means *the entry was deleted
    after the announcement* — a fact worth recording, not an error state. The
    row loses no identity by it: ``call_event_id`` already carries the entry id
    and the history index (``qce:<entry id>:<index>``), and ``organization_id``
    stays NOT NULL, so a surviving row is never unscoped. The decision record is
    ``docs/decisions/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md``.

    What ``language`` means, and when that changed (R-2, 2026-12-08)
    ---------------------------------------------------------------
    Since R-2 (decision O-1) ``language`` records **the language the facility was
    configured to announce in, as resolved by the configuration owner, at claim
    time** — taken from the signed assertion the organisation service mints beside
    ``GET /api/v1/orgs/{org_id}/announcement-pack`` and verified by the queue
    service (``common.announcement_attestation``). ``""`` means *not known*: no
    assertion, an expired one, one that was not ours, or one minted for another
    organisation. It is absence, never a substituted language.

    Rows written **before** R-2 hold something different: the *terminal's own
    account* of what it spoke (narrowed to the declared vocabulary by the
    O-P3A6-14 residual R-1). Those rows cannot be re-interpreted — nothing records
    which terminal sent which value, and no backfill is approved — so a reader
    must treat pre-R-2 rows as attestations and post-R-2 rows as resolutions. The
    column type did not change (it was, and stays, ``NOT NULL`` text with ``""``
    as its "not known" value), so no migration accompanies R-2. The decision
    record is ``docs/decisions/AMSDP_R2_Authoritative_Facility_Language_Decision_Brief_V1.0.md``.
    """

    __tablename__ = "queue_announcement_deliveries"
    __service__ = "queuing"

    id                 = Column(String, primary_key=True, default=_new_id)
    organization_id    = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id          = Column(String, ForeignKey("branches.id"))
    # Nullable + ON DELETE SET NULL: the announcement history is the record and
    # it outlives the queue entry it announced (O-MP33-7).
    queue_entry_id     = Column(String, ForeignKey("queue_entries.id",
                                                   ondelete="SET NULL"))
    call_event_id      = Column(String(120), nullable=False, unique=True)
    language           = Column(String(8), nullable=False, server_default="")
    voice_pack_id      = Column(String(80), nullable=False, server_default="")
    voice_pack_version = Column(Integer, nullable=False, server_default="0")
    transport          = Column(String(20), nullable=False, server_default="")
    requested_by       = Column(String, nullable=False)
    requested_by_role  = Column(String(30))
    requested_at       = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    status             = Column(String(24), nullable=False, server_default="requested")
    outcome_at         = Column(DateTime(timezone=True))
    outcome_reason     = Column(String(120), nullable=False, server_default="")

    __table_args__ = (
        # No separate index on ``call_event_id``: the UNIQUE constraint above
        # already maintains a B-tree on it (the same lesson recorded for
        # ``TrackingToken.token_hash`` in Sequence 4, SEQ4-INDEX-P3).
        Index("idx_queue_announcement_entry", "queue_entry_id"),
        Index("idx_queue_announcement_org_time", "organization_id", "requested_at"),
    )


class QueueDisplay(Base):
    """MP-35 / MD-01 — one configured public queue board.

    Until now a branch had exactly one board: the route carried the org and
    branch and nothing else, so every television in the building showed the same
    doctors.  A display is the missing *configuration* object — which doctors a
    screen shows, in which language, and which optional fields it may publish.

    Tenancy
    -------
    ``organization_id`` is the tenant key and is derived from the branch, never
    from a request body: the resolver refuses a display whose organization does
    not match the branch in the URL, so a mis-typed row cannot publish another
    tenant's doctors.  ``(branch_id, code)`` is unique — the code is the public
    handle in ``?display=<code>`` and two screens must not be able to collide.

    Scope
    -----
    ``branch``      every doctor with entries at the branch (the historic board)
    ``doctors``     exactly the rows in :class:`QueueDisplayDoctor`; an empty
                    membership is an **empty** board, never "all doctors", so a
                    configuration mistake cannot widen a public feed
    ``department``  doctors whose assigned room sits in ``department_id``
    ``room``        doctors whose assigned room **is** ``room_id``

    The two scope columns carry a CHECK constraint each: a half-configured
    department/room display is refused by the database, not only by the service.

    Publication policy (MD-17)
    --------------------------
    ``show_room``, ``show_estimated_wait`` and ``show_waiting_count`` are
    enforced **server-side**: a field switched off is absent from the response
    body, because hiding it in CSS would make the browser the safety boundary.
    ``footer_text`` is facility-owned wording, rendered in the display language.

    Lifecycle
    ---------
    ``active`` | ``disabled``.  A disabled display 404s exactly like an unknown
    one.  Deleting is deliberately not offered: it would orphan audit rows, and
    the audit trail is append-only (spec §5.1 item 6).
    """

    __tablename__ = "queue_displays"
    __service__ = "queuing"

    id                 = Column(String, primary_key=True, default=_new_id)
    organization_id    = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id          = Column(String, ForeignKey("branches.id"), nullable=False)
    name               = Column(String(120), nullable=False)
    code               = Column(String(40), nullable=False)
    #: 'bn' | 'en' — the board's configured language, above any device setting.
    language           = Column(String(2), nullable=False, server_default="bn")
    #: 'branch' | 'doctors' | 'department' | 'room'
    scope_type         = Column(String(20), nullable=False, server_default="branch")
    department_id      = Column(String, ForeignKey("facility_departments.id"))
    room_id            = Column(String, ForeignKey("facility_rooms.id"))
    footer_text        = Column(String(160), nullable=False, server_default="")
    show_room          = Column(Boolean, nullable=False, server_default=text("true"))
    show_estimated_wait = Column(Boolean, nullable=False, server_default=text("true"))
    show_waiting_count = Column(Boolean, nullable=False, server_default=text("true"))
    status             = Column(String(20), nullable=False, server_default="active")
    created_by         = Column(String, ForeignKey("staff_users.id"))
    created_at         = Column(DateTime(timezone=True), default=_utcnow)

    __table_args__ = (
        UniqueConstraint("branch_id", "code", name="uq_display_branch_code"),
        CheckConstraint("scope_type IN ('branch', 'doctors', 'department', 'room')",
                        name="ck_display_scope_type"),
        CheckConstraint("language IN ('bn', 'en')", name="ck_display_language"),
        CheckConstraint("status IN ('active', 'disabled')", name="ck_display_status"),
        # A department/room scope without its target would otherwise fall back to
        # the whole branch — the exact widening the specification forbids.
        CheckConstraint("scope_type <> 'department' OR department_id IS NOT NULL",
                        name="ck_display_department_scope"),
        CheckConstraint("scope_type <> 'room' OR room_id IS NOT NULL",
                        name="ck_display_room_scope"),
        Index("idx_display_branch", "branch_id"),
        Index("idx_display_org", "organization_id"),
    )


class QueueDisplayDoctor(Base):
    """MD-02 — the doctor membership of a ``scope_type='doctors'`` display.

    A join table rather than a JSON column: membership is read on **every poll**
    of a public screen, so it must be an indexed SQL predicate, and a doctor id
    must be checked to belong to the display's own organization and branch when
    it is written.  ``(display_id, doctor_id)`` is the primary key, so the same
    doctor cannot be added twice.
    """

    __tablename__ = "queue_display_doctors"
    __service__ = "queuing"

    display_id = Column(String, ForeignKey("queue_displays.id"), primary_key=True)
    doctor_id  = Column(String, ForeignKey("doctors.id"), primary_key=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow)

    __table_args__ = (
        # The resolver filters by doctor; the composite PK is display-first.
        Index("idx_display_doctor_doctor", "doctor_id"),
    )


# ---------------------------------------------------------------------------
# Audit — service: audit
# ---------------------------------------------------------------------------

class TrackingToken(Base):
    """PQT tracking token — one per eligible appointment.

    Per the Gate 1 security model:
    - token_hash = sha256(raw_token + pepper).hexdigest()   (UNIQUE)
    - Pepper is a backend env var (AMSDP_TRACKING_PEPPER), never stored here.
    - token_prefix = first 8 base64 chars of raw token (display reference only).
    - Revoked/expired rows return 404 (indistinguishable from never-issued).
    """
    __tablename__ = "tracking_tokens"
    __service__ = "appointment"

    id              = Column(String, primary_key=True, default=_new_id)
    appointment_id  = Column(String, ForeignKey("appointments.id"), nullable=False, unique=True)
    token_hash      = Column(String(64), nullable=False)
    token_prefix    = Column(String(8), nullable=False)
    status          = Column(String(20), nullable=False, default="active")
    eligible_at     = Column(DateTime(timezone=True), default=_utcnow)
    revoked_at      = Column(DateTime(timezone=True))
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    appointment     = relationship("Appointment", backref="tracking_token")

    # Declared exactly as the migrated database has it.  ``a1f2b3c4d5e6`` also
    # created a plain index (``ix_tracking_tokens_hash``) on the same column; a
    # UNIQUE constraint already maintains a B-tree on ``token_hash``, so the
    # extra index only added write cost and planner noise (Sequence 4 finding
    # SEQ4-INDEX-P3).  Migration ``e6c1a9b3d5f8`` drops it, so the model must not
    # declare it or ``alembic check`` would report drift.
    __table_args__ = (
        UniqueConstraint("token_hash", name="tracking_tokens_token_hash_key"),
    )


class TrackingRateBucket(Base):
    """MP-25 / GAP-20 — one durable request budget for the public tracking page.

    The limiter that protected ``/api/track/{token}`` lived in a module-level
    dict, so it counted per **process**: two uvicorn workers meant two budgets,
    and a restart reset every counter to zero.  A budget that a deploy can erase
    is not a budget.

    One row per bucket (the client address, prefixed so a future consumer cannot
    collide with it) holding the start of the current window and the number of
    requests already counted in it.  The row is the unit of contention: the
    allocation is a single ``INSERT … ON CONFLICT DO UPDATE`` statement, so two
    workers racing on the same bucket are serialised by the database rather than
    by hope (``common/rate_limit.py``).

    Nothing here identifies a person: a bucket is an address, not a patient, and
    no path, token or query string is stored.
    """

    __tablename__ = "tracking_rate_buckets"
    __service__ = "appointment"

    bucket            = Column(String(120), primary_key=True)
    window_started_at = Column(DateTime(timezone=True), nullable=False)
    hits              = Column(Integer, nullable=False, server_default="0")


class AuditEvent(Base):
    __tablename__ = "audit_events"
    __service__ = "audit"

    id              = Column(String, primary_key=True, default=_new_id)
    service         = Column(String(50), nullable=False)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id       = Column(String, ForeignKey("branches.id"))
    action          = Column(String(50), nullable=False)
    target_type     = Column(String(50), nullable=False)
    target_id       = Column(String, nullable=False)
    actor_id        = Column(String, nullable=False)
    actor_role      = Column(String(30))
    before          = Column(JSON)
    after           = Column(JSON)
    reason          = Column(Text, default="")
    timestamp       = Column(DateTime(timezone=True), default=_utcnow)

    organization    = relationship("Organization")


# ---------------------------------------------------------------------------
# Platform audit events — service: platform (O-SaaS-2)
# ---------------------------------------------------------------------------
# Platform-only events belong in ``platform_audit_events``, separate from
# tenant-affecting events in ``audit_events``.  This table has NO
# ``organization_id`` — platform events are not scoped to a tenant.
# Per O-SaaS-10, the actor is identified by named platform operator identity
# plus platform role, minimizing unnecessary personal information.
# ---------------------------------------------------------------------------


class PlatformAuditEvent(Base):
    """Audit event for platform-only operations (O-SaaS-2, O-SaaS-10).

    Tenant-affecting events go to ``audit_events`` with a non-null
    ``organization_id``.  Platform-only events (platform operator provisioning,
    tenant suspension, cross-org support access initiated from the platform
    plane) go here.
    """

    __tablename__ = "platform_audit_events"
    __service__ = "platform"

    id                = Column(String, primary_key=True, default=_new_id)
    service           = Column(String(50), nullable=False)
    action            = Column(String(50), nullable=False)
    target_type       = Column(String(50), nullable=False)
    target_id         = Column(String, nullable=False)
    actor_id          = Column(String, nullable=False)
    actor_role        = Column(String(30), nullable=False)
    before            = Column(JSON)
    after             = Column(JSON)
    reason            = Column(Text, default="")
    timestamp         = Column(DateTime(timezone=True), default=_utcnow)

    __table_args__ = (
        Index("idx_platform_audit_action", "action"),
        Index("idx_platform_audit_time", "timestamp"),
    )


# ---------------------------------------------------------------------------
# Platform support grants — VS-11 / architecture §K.2
# ---------------------------------------------------------------------------


class PlatformSupportGrant(Base):
    """A tenant-consented, time-boxed platform support entry.

    A platform administrator may *request* access to one tenant module for a
    stated purpose and at most 60 minutes; the tenant's own administrator must
    consent before it becomes active.  The grant never impersonates a tenant
    user and confers no tenant role.  Entry (consent), use, expiry and revocation
    are audited in both the tenant trail and the platform trail.
    """

    __tablename__ = "platform_support_grants"
    __service__ = "platform"

    id                  = Column(String, primary_key=True, default=_new_id)
    organization_id     = Column(String, ForeignKey("organizations.id"),
                                 nullable=False)
    module              = Column(String(50), nullable=False)
    purpose             = Column(String(200), nullable=False)
    #: pending_consent | active | revoked | expired
    status              = Column(String(20), nullable=False,
                                 default="pending_consent")
    requested_by        = Column(String, nullable=False)
    requested_by_role   = Column(String(30), nullable=False)
    requested_at        = Column(DateTime(timezone=True), default=_utcnow)
    proposed_minutes    = Column(Integer, nullable=False)
    consented_by        = Column(String)
    consented_by_role   = Column(String(30))
    consented_at        = Column(DateTime(timezone=True))
    expires_at          = Column(DateTime(timezone=True))
    revoked_by          = Column(String)
    revoked_at          = Column(DateTime(timezone=True))
    ended_at            = Column(DateTime(timezone=True))
    ended_reason        = Column(String(100), default="")
    created_at          = Column(DateTime(timezone=True), default=_utcnow)

    organization = relationship("Organization")

    __table_args__ = (
        Index("idx_support_grant_org_status", "organization_id", "status"),
        Index("idx_support_grant_expiry", "expires_at"),
        CheckConstraint(
            "status IN ('pending_consent','active','revoked','expired')",
            name="ck_support_grant_status"),
        CheckConstraint(
            "proposed_minutes >= 1 AND proposed_minutes <= 60",
            name="ck_support_grant_minutes"),
    )


# ---------------------------------------------------------------------------
# Contact verification — VS-12 / architecture §I.3
# ---------------------------------------------------------------------------


class AccountVerificationChallenge(Base):
    """One verification challenge for either plane — the shared state machine.

    Architecture V1.3.2 §I.3: a staff identity and a patient account have the
    same lifecycle (issue, expire, count attempts, consume once) and differ only
    in what completion writes, so there is **one** table and the owner is a
    database fact:

    * ``ck_challenge_one_owner`` — exactly one of ``staff_user_id`` /
      ``patient_account_id`` is populated and it matches ``owner_kind``.
    * ``uq_challenge_live_owner`` — at most one live challenge per
      ``(owner_kind, owner, purpose)``; the owner namespace leads the key so a
      staff id and a patient id that happen to be the same string can never
      collide.

    The code is stored hashed with a per-challenge salt; the destination only as
    a mask (``017****1234``) and a salted hash.  ``consumed_at`` is set once and
    never cleared — that is what makes a replay refuse.
    """

    __tablename__ = "account_verification_challenges"
    __service__ = "identity"

    id                 = Column(String, primary_key=True, default=_new_id)
    #: 'staff' | 'patient' — the owner namespace, and the leading key column.
    owner_kind         = Column(String(16), nullable=False)
    staff_user_id      = Column(String, ForeignKey("staff_users.id"))
    patient_account_id = Column(String, ForeignKey("patient_accounts.id"))
    organization_id    = Column(String, ForeignKey("organizations.id"))
    #: 'registration' | 'contact_change'
    purpose            = Column(String(32), nullable=False,
                                default="registration")
    channel            = Column(String(20), nullable=False)
    destination_masked = Column(String(64), nullable=False)
    destination_hash   = Column(String(64), nullable=False)
    code_hash          = Column(String(64), nullable=False)
    code_salt          = Column(String(32), nullable=False)
    attempts           = Column(Integer, nullable=False, default=0,
                                server_default=text("0"))
    max_attempts       = Column(Integer, nullable=False, default=5,
                                server_default=text("5"))
    sent_at            = Column(DateTime(timezone=True), nullable=False)
    expires_at         = Column(DateTime(timezone=True), nullable=False)
    consumed_at        = Column(DateTime(timezone=True))
    superseded_at      = Column(DateTime(timezone=True))

    __table_args__ = (
        CheckConstraint(
            "(owner_kind = 'staff' AND staff_user_id IS NOT NULL "
            "AND patient_account_id IS NULL) OR "
            "(owner_kind = 'patient' AND patient_account_id IS NOT NULL "
            "AND staff_user_id IS NULL)",
            name="ck_challenge_one_owner"),
        CheckConstraint("attempts >= 0 AND max_attempts >= 1",
                        name="ck_challenge_attempts"),
        # One live challenge per (owner namespace, owner, purpose).  The partial
        # predicate is the "live" part: consumed and superseded rows stay as
        # history and never block a new challenge.
        Index("uq_challenge_live_owner", "owner_kind",
              text("COALESCE(staff_user_id, patient_account_id)"), "purpose",
              unique=True,
              postgresql_where=text("consumed_at IS NULL AND superseded_at IS NULL")),
        Index("idx_challenge_org", "organization_id"),
    )


# ---------------------------------------------------------------------------
# Payments — VS-13 (append-only money trail)
# ---------------------------------------------------------------------------


class Payment(Base):
    """One recorded capture against an appointment (VS-13 §P10).

    **Never updated.**  A refund or a reversal is a new ``payment_refunds`` row
    pointing here, so the original capture stays byte-identical and the totals
    are re-derivable from the constituent rows (VS-13 §P7.3, §P7.6).

    Amounts are integer minor units in a ``CHECK … > 0`` column; the currency is
    the single MVP currency.  ``provider`` / ``provider_reference`` are NULL for
    a cash capture and are the same columns a mobile-financial-service provider
    would fill later — the record shape does not change (VS-13 §P2).

    There is **no card column**: no number, no expiry, no CVV, no PIN.  A
    request carrying one is refused by the schema (``extra="forbid"``).
    """

    __tablename__ = "payments"
    __service__ = "appointment"

    id                 = Column(String, primary_key=True, default=_new_id)
    organization_id    = Column(String, ForeignKey("organizations.id"),
                                nullable=False)
    branch_id          = Column(String, ForeignKey("branches.id"))
    appointment_id     = Column(String, ForeignKey("appointments.id"),
                                nullable=False)
    patient_id         = Column(String, ForeignKey("patients.id"))
    #: 'cash' | 'online' — 'online' is refused while no provider is configured
    method             = Column(String(20), nullable=False,
                                server_default=text("'cash'"))
    provider           = Column(String(60))
    provider_reference = Column(String(120))
    amount_minor       = Column(Integer, nullable=False)
    currency           = Column(String(3), nullable=False,
                                server_default=text("'BDT'"))
    idempotency_key    = Column(String(120), nullable=False)
    receipt_number     = Column(String(40), nullable=False, unique=True)
    note               = Column(String(200), server_default=text("''"))
    recorded_by        = Column(String, nullable=False)
    recorded_role      = Column(String(30), nullable=False)
    created_at         = Column(DateTime(timezone=True), default=_utcnow)

    organization = relationship("Organization")

    __table_args__ = (
        CheckConstraint("amount_minor > 0", name="ck_payment_amount_positive"),
        CheckConstraint("currency = 'BDT'", name="ck_payment_currency_bdt"),
        CheckConstraint("method IN ('cash','online')", name="ck_payment_method"),
        UniqueConstraint("organization_id", "idempotency_key",
                         name="uq_payment_org_idempotency"),
        Index("idx_payment_org_created", "organization_id", "created_at"),
        Index("idx_payment_appointment", "appointment_id"),
        Index("idx_payment_branch", "branch_id"),
    )


class PaymentRefund(Base):
    """An appended refund or reversal — the only way money goes back (VS-13 §P7.3)."""

    __tablename__ = "payment_refunds"
    __service__ = "appointment"

    id              = Column(String, primary_key=True, default=_new_id)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    payment_id      = Column(String, ForeignKey("payments.id"), nullable=False)
    amount_minor    = Column(Integer, nullable=False)
    currency        = Column(String(3), nullable=False,
                             server_default=text("'BDT'"))
    #: 'refund' | 'reversal'
    kind            = Column(String(20), nullable=False,
                             server_default=text("'refund'"))
    reason          = Column(String(200), server_default=text("''"))
    idempotency_key = Column(String(120), nullable=False)
    recorded_by     = Column(String, nullable=False)
    recorded_role   = Column(String(30), nullable=False)
    created_at      = Column(DateTime(timezone=True), default=_utcnow)

    payment = relationship("Payment")

    __table_args__ = (
        CheckConstraint("amount_minor > 0", name="ck_refund_amount_positive"),
        CheckConstraint("kind IN ('refund','reversal')", name="ck_refund_kind"),
        UniqueConstraint("organization_id", "idempotency_key",
                         name="uq_refund_org_idempotency"),
        Index("idx_refund_payment", "payment_id"),
        Index("idx_refund_org_created", "organization_id", "created_at"),
    )


class PaymentReconciliationRef(Base):
    """A provider's statement that a reference settled (VS-13 §P10).

    Written only by a provider integration, so it is empty while no provider is
    configured — and the reconciliation endpoint says so instead of reporting a
    settlement it never received.
    """

    __tablename__ = "payment_reconciliation_refs"
    __service__ = "appointment"

    id                   = Column(String, primary_key=True, default=_new_id)
    organization_id      = Column(String, ForeignKey("organizations.id"),
                                  nullable=False)
    payment_id           = Column(String, ForeignKey("payments.id"),
                                  nullable=False)
    provider             = Column(String(60), nullable=False)
    provider_reference   = Column(String(120), nullable=False)
    settled_amount_minor = Column(Integer, nullable=False)
    currency             = Column(String(3), nullable=False,
                                  server_default=text("'BDT'"))
    source               = Column(String(30), nullable=False,
                                  server_default=text("'provider'"))
    recorded_by          = Column(String, nullable=False,
                                  server_default=text("''"))
    created_at           = Column(DateTime(timezone=True), default=_utcnow)

    payment = relationship("Payment")

    __table_args__ = (
        CheckConstraint("settled_amount_minor >= 0",
                        name="ck_reconciliation_settled_non_negative"),
        UniqueConstraint("provider", "provider_reference",
                         name="uq_reconciliation_provider_reference"),
        Index("idx_reconciliation_payment", "payment_id"),
        Index("idx_reconciliation_org", "organization_id"),
    )


class Notification(Base):
    """Persistent notification outbox row (BR §35–§36, PQV §D, M9 §14).

    One row per (event, channel, recipient context). Rows are never deleted:
    obsolete pending rows are moved to ``cancelled`` so the record of what was
    scheduled remains auditable.

    Delivery states (PQV §D.8):
    ``pending`` → ``processing`` → ``sent`` (provider accepted) →
    ``delivered`` (provider ack only) | ``failed`` | ``retry_scheduled`` |
    ``cancelled``.

    A mock adapter never sets ``delivered``.
    """

    __tablename__ = "notifications"
    __service__ = "notifications"

    id                = Column(String, primary_key=True, default=_new_id)
    organization_id   = Column(String, ForeignKey("organizations.id"), nullable=False)
    branch_id         = Column(String, ForeignKey("branches.id"))
    appointment_id    = Column(String, ForeignKey("appointments.id"))
    queue_entry_id    = Column(String)
    patient_id        = Column(String, ForeignKey("patients.id"))
    notification_type = Column(String(40), nullable=False)   # appointment_confirmation | pre_visit_reminder
    channel           = Column(String(20), nullable=False)   # whatsapp | sms
    recipient_mobile  = Column(String(30), nullable=False)
    payload           = Column(JSON, default=dict)
    dedup_key         = Column(String(160), nullable=False, unique=True)
    status            = Column(String(20), nullable=False, default="pending")
    attempt_count     = Column(Integer, nullable=False, default=0)
    max_attempts      = Column(Integer, nullable=False, default=3)
    scheduled_at      = Column(DateTime(timezone=True), nullable=False)
    next_attempt_at   = Column(DateTime(timezone=True))
    last_attempt_at   = Column(DateTime(timezone=True))
    sent_at           = Column(DateTime(timezone=True))
    delivered_at      = Column(DateTime(timezone=True))
    provider          = Column(String(40), default="mock")
    provider_message_id = Column(String(120))
    error             = Column(String(500))
    cancel_reason     = Column(String(200))
    cancelled_at      = Column(DateTime(timezone=True))
    created_at        = Column(DateTime(timezone=True), default=_utcnow)
    updated_at        = Column(DateTime(timezone=True), default=_utcnow,
                               onupdate=_utcnow)

    organization      = relationship("Organization")

    __table_args__ = (
        Index("idx_notif_org_status", "organization_id", "status"),
        Index("idx_notif_due", "status", "scheduled_at"),
        Index("idx_notif_appointment", "appointment_id"),
    )
