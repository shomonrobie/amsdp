"""VS-04-FU-01 — the effective operational role, resolved from the database.

`VS-04` recorded the gap this module closes: settlement (`identity.staff_admin.
settle_assignments`) moves a ``scheduled`` row to ``active`` and copies the role
into ``staff_users.role``, but the **authorisation boundary** built the principal
from the token's ``role`` claim, minted at sign-in and valid for twelve hours.
So a scheduled change was, for an already-signed-in person, up to twelve hours
late — and for a person who never signed in again, never effective at all.

The rule here is Option C of the `VS-04-FU-01` preparation package, with the
Product Owner's answers recorded in the decision record:

* **The instant decides, not the status column.**  The row that decides is the
  one with the greatest ``effective_from`` among the applicable rows for
  ``(staff_user_id, organization_id)``.  A row is applicable only when its own
  instant has arrived (``effective_from <= now``) — an ``active`` row is gated
  exactly like a ``scheduled`` one, so an assignment can never become effective
  before its ``effective_from``, whatever the row says (Product Owner correction
  `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`, 2026-12-15).  A due-but-unsettled
  ``scheduled`` row is the truth from its instant, before any sweep runs.  The
  token's ``role`` claim is advisory only.
* **A cancelled or ended row never applies.**  An ended tenure is not
  resurrected and a cancelled schedule never activates.
* **The fallback is load-bearing and narrow.**  ``staff_users.role`` is used
  only when the pair has **no** assignment rows at all — every principal created
  by onboarding, platform provisioning, the demo seed or a test fixture.  When
  rows exist but none applies at this instant, the answer **fails closed**: a
  :class:`RoleResolutionError` is raised and the caller refuses the request.  A
  query that only looked at ``active``/``scheduled`` rows and fell back when it
  found none would resurrect the stale record of a person whose tenure ended.
* **One definition, two readers.**  ``common.auth`` (both dependencies) and the
  role-assignment read route call this module, so a screen can never show a role
  the server would not enforce.
* **Tenant-scoped by construction.**  Every query filters on the
  ``organization_id`` the token (or the staff row, for an admin read) names; the
  tenant key is ``organization_id`` and nothing else (`.clinerules` §3).
"""

from collections import namedtuple
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import inspect as sa_inspect

from .models import StaffRoleAssignment

#: ``source`` values returned by :func:`resolve_effective_role`.
SOURCE_ASSIGNMENT = "assignment"
SOURCE_STAFF_RECORD = "staff_record"

#: The row statuses that may ever apply.  Both are gated on
#: ``effective_from <= now``; ``ended`` and ``cancelled`` never apply.
LIVE_STATUSES = ("active", "scheduled")


class RoleResolutionError(RuntimeError):
    """Assignment history exists for the pair, but no interval applies now.

    Deliberately an error and not an empty answer: the one thing that must never
    happen is a silent fall back to ``staff_users.role`` for a person whose
    tenure ended or whose schedule was cancelled.
    """


def now_utc() -> datetime:
    """The one clock effective-role resolution and settlement share.

    ``identity.staff_admin._now`` delegates here, so a test can pin a single
    instant and neither half of the promise — *settled* and *effective* — can
    read a different clock (Product Owner correction
    `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`).  No clock library, no
    process-wide patching: one function.
    """
    return datetime.now(timezone.utc)


def _as_utc(value: Optional[datetime], *, default: datetime) -> datetime:
    """A timezone-aware instant; a naive value is read as UTC, never as local."""
    if value is None:
        return default
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def effective_assignment(session, *, staff_user_id: str, organization_id: str,
                         now: Optional[datetime] = None) -> Optional[StaffRoleAssignment]:
    """The assignment in force for ``(staff_user_id, organization_id)`` at *now*.

    Return contract:

    * a ``StaffRoleAssignment`` row — the decisive tenure (greatest
      ``effective_from`` among the applicable rows, see below);
    * ``None`` — the pair has **no** assignment rows at all, or the table does
      not exist yet (pre-migration).  Callers fall back to ``staff_users.role``;
    * raises :class:`RoleResolutionError` when rows exist but none applies at
      *now*.

    Applicability — the instant decides, and the status must be live:

    * ``active`` — applies **only** from its own instant
      (``effective_from <= now``).  *Never early* is a property of the instant,
      not of the status column: a row whose ``effective_from`` is still ahead of
      *now* does not decide, even when its status says ``active`` (Product Owner
      correction `AMSDP-PO-VS04FU01-REVIEW-CORRECTION-01`).
    * ``scheduled`` — the same rule: applicable from ``effective_from <= now``.
      That is what makes a due-but-unsettled change effective before any sweep
      runs.
    * ``ended`` / ``cancelled`` — never apply.

    Consequence, stated rather than hidden: eligibility is read on this process's
    clock, so a settled row whose instant is ahead of that clock does not apply
    until the clock reaches it.  The AMSDP services run on one host and read one
    clock; the alternative — trusting ``active`` — is the hole this correction
    closes.

    A database error propagates: the caller fails closed rather than granting a
    claim it could not check.
    """
    if not sa_inspect(session.get_bind()).has_table("staff_role_assignments"):
        return None
    moment = _as_utc(now, default=now_utc())
    rows = session.query(StaffRoleAssignment).filter(
        StaffRoleAssignment.staff_user_id == staff_user_id,
        StaffRoleAssignment.organization_id == organization_id,
    ).order_by(StaffRoleAssignment.effective_from.desc()).all()
    if not rows:
        return None
    for row in rows:
        if row.status not in LIVE_STATUSES:
            continue
        if _as_utc(row.effective_from, default=moment) <= moment:
            return row
    raise RoleResolutionError(
        "no effective assignment interval for staff "
        f"{staff_user_id} at {moment.isoformat()}"
    )


#: The resolved scope tuple — what a caller's tenure says, and where it says it.
ResolvedScope = namedtuple(
    "ResolvedScope",
    ["role", "branch_id", "floor_id", "doctor_id", "source"],
)


def resolve_effective_scope(session, *, staff_user_id: str, organization_id: str,
                            fallback_role: str,
                            fallback_branch_id: Optional[str],
                            now: Optional[datetime] = None) -> ResolvedScope:
    """The effective tenure's role, branch, floor and doctor — one shared rule.

    ``fallback_role`` / ``fallback_branch_id`` are the staff record's own
    projection, used **only** when the pair has no assignment rows at all.
    A pair whose history exists but no interval applies raises
    :class:`RoleResolutionError`; the staff record is never substituted for it.

    ``floor_id`` and ``doctor_id`` (VS-05, `POB-06`…`POB-08`) come from the
    decisive row; they are ``None`` on the fallback path because the staff
    record carries no floor, and a doctor-scoped caller with no doctor fails
    closed rather than widening.
    """
    row = effective_assignment(
        session, staff_user_id=staff_user_id, organization_id=organization_id,
        now=now)
    if row is None:
        return ResolvedScope(fallback_role, fallback_branch_id, None, None,
                             SOURCE_STAFF_RECORD)
    return ResolvedScope(row.role, row.branch_id,
                         getattr(row, "floor_id", None),
                         getattr(row, "doctor_id", None),
                         SOURCE_ASSIGNMENT)


def resolve_effective_role(session, *, staff_user_id: str, organization_id: str,
                           fallback_role: str,
                           fallback_branch_id: Optional[str],
                           now: Optional[datetime] = None):
    """``(role, branch_id, source)`` — the original three-field view.

    Kept for the readers that only need the role and branch; the scope fields
    are available through :func:`resolve_effective_scope`.
    """
    scope = resolve_effective_scope(
        session, staff_user_id=staff_user_id, organization_id=organization_id,
        fallback_role=fallback_role, fallback_branch_id=fallback_branch_id,
        now=now)
    return scope.role, scope.branch_id, scope.source
