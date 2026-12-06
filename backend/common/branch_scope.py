"""DR-WORK-03 — the branches a principal may work in, computed on the server.

The decision brief
(``docs/decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md``)
recommended **Option A** — one *active* branch per session, carried by the token,
chosen from the branches the principal is actually assigned to.  The Product
Owner approved that direction on 2026-12-03 (branch-specific appointment and
queue tokens; a picker limited to the branches assigned to the logged-in doctor;
separate branch-specific schedule, appointment and queue views; an optional
read-only all-branches overview; no merging of actual queue entries across
branches; backend enforcement of branch assignment and access scope).

This module is the single answer to *"which branches may this person work in?"*
Every surface that offers or enforces a branch asks it here, so the picker and
the enforcement cannot disagree:

* ``GET  /api/v1/me/branches``          — the permitted set (organization service);
* ``POST /api/v1/staff/session/branch`` — validates the chosen branch before a
  token is re-issued (identity service);
* ``GET  /api/v1/worklist/branches``    — the read-only overview (appointment
  service);
* ``common.auth`` — validates a **switched** doctor session on every request, so
  a revoked assignment takes effect on the next call rather than at token expiry.

What is *not* re-derived here
------------------------------
The branch a request may read is still taken from the token by
``appt_filters.apply_branch_scope`` / ``require_branch_access`` /
``branch_accessible`` — a foreign branch stays the non-disclosing 404
DR-SCOPE-01/02 established.  ``permitted`` answers *may this person choose this
branch for a session*; it never widens what an existing session may read.

Where the permitted set comes from (no migration, ``.clinerules`` §3)
---------------------------------------------------------------------
* ``organization`` — an organization-wide principal (``org_admin``,
  ``super_admin``, a holder of ``platform.cross_org``): every branch of the
  organization.  This is the behaviour ``/api/v1/me/branches`` has always had.
* ``doctor_branch`` — a **doctor**: every branch with an *active*
  ``doctor_branches`` row for one of their assigned doctors (that table is where
  the assignment data already lives — brief §3), unioned with…
* ``staff`` — …the branch their staff record holds, when one is set.  A doctor
  whose staff record names a branch still works there even if no
  ``doctor_branches`` row was ever written (legacy and seeded records).

The tenant key stays ``organization_id``: every branch is filtered to the
caller's own organization, and a branch of another organization can never enter
the set (``.clinerules`` §3).

Deferred on purpose (recorded, not silently dropped)
----------------------------------------------------
* **Q-3** — a *non-doctor* staff member (receptionist, assistant) working across
  branches needs either a new assignment table (a migration) or an owner decision
  on a grant-only arrangement.  Nothing here invents one: for every role except
  ``doctor`` the permitted set is the branch their staff record holds.
* **Q-5** — travel time and cross-branch conflict rules (a doctor cannot be in
  two branches at once) have no model in this product and are out of scope.
"""

from typing import Iterable, Optional

from fastapi import HTTPException
from sqlalchemy import or_

from .models import Branch, DoctorBranch

#: Source of a permitted branch, in the API payload.
ORGANIZATION = "organization"
DOCTOR_BRANCH = "doctor_branch"
STAFF_BRANCH = "staff"

#: Roles whose session may hold more than one branch.  ``doctor`` only — Q-3.
MULTI_BRANCH_ROLES = ("doctor",)

#: The status a branch must hold to be an **operating** branch (D-PICK-1).
#:
#: A branch is retired, never deleted (``.clinerules`` §3 — the audit trail and
#: every historical row keep pointing at it), so ``status`` is the only thing that
#: says whether it may still be chosen for, or used by, *new* work.  This constant
#: and :func:`is_operating_status` are the one place that decision is written; the
#: permitted set, the branch catalogue's filter and the write guard
#: (``common.operating_branch``) all read it rather than re-spelling "active".
OPERATING_STATUS = "active"


def is_operating_status(status) -> bool:
    """True when *status* means "this branch may host new work".

    A NULL status is read as operating: such rows predate the status column and
    were never explicitly retired, so hiding them would be a silent outage.  The
    same reading ``queuing.display._active`` applies to branches and rosters.
    """
    return (status or OPERATING_STATUS) == OPERATING_STATUS


def operating_only(column):
    """``column`` narrowed to operating rows — the SQL twin of the rule above."""
    return or_(column == OPERATING_STATUS, column.is_(None))


def branch_is_operating(session, branch_id: Optional[str]) -> bool:
    """Whether *branch_id* names an operating branch.

    ``True`` for a blank id (nothing was named, so nothing is retired) and for an
    id that names **no** branch: this answers "has this branch been *retired*",
    and every route that uses a branch claim resolves the branch itself and
    answers an unknown identifier with the non-disclosing 404 — so returning
    ``True`` here authorises nothing.
    """
    target = str(branch_id or "").strip()
    if not target:
        return True
    row = session.query(Branch.status).filter(Branch.id == target).first()
    if row is None:
        return True
    return is_operating_status(row[0])


def require_operating_branch(session, branch_id: Optional[str],
                             organization_id: Optional[str],
                             detail: str = "branch is not active") -> None:
    """Refuse a new operational action aimed at a retired branch (D-PICK-1).

    The **tenant** answer keeps its own rule: a branch of another organization is
    :func:`require_organization_branch`'s non-disclosing 404, because "there is no
    such branch here" must not be distinguishable from "it exists elsewhere".
    This helper answers only the *status* question, and answers it with 422 —
    the request named a branch that cannot accept new work, which is a
    validation failure of this request, not a permission the caller lacks.  The
    service-wide denial-audit middleware records it (``.clinerules`` §3).
    """
    target = str(branch_id or "").strip()
    if not target:
        return
    if not branch_in_organization(session, target, organization_id):
        raise HTTPException(404, "not found")
    if not branch_is_operating(session, target):
        raise HTTPException(422, detail)


def _clean_ids(values: Optional[Iterable[str]]) -> list[str]:
    """``values`` as a de-duplicated list of non-empty strings, order preserved."""
    out: list[str] = []
    for value in values or ():
        text = str(value or "").strip()
        if text and text not in out:
            out.append(text)
    return out


def active_doctor_branches(session, doctor_ids: Optional[Iterable[str]],
                           organization_id: str) -> dict:
    """``{branch_id: DoctorBranch}`` for the doctors' **active** assignments.

    Only ``status = 'active'`` rows count: deactivating an assignment is how a
    doctor is taken out of a branch, and it must empty the picker as well as the
    scope (the same reasoning ``_load_assigned_doctor_ids`` applies to doctor
    assignments).  The join to ``Branch`` is what keeps another organization's
    branch out of the set even if a stale row points at one.
    """
    ids = _clean_ids(doctor_ids)
    if not ids:
        return {}
    rows = (session.query(DoctorBranch)
            .join(Branch, Branch.id == DoctorBranch.branch_id)
            .filter(DoctorBranch.doctor_id.in_(ids),
                    DoctorBranch.status == "active",
                    Branch.organization_id == organization_id)
            .all())
    found: dict = {}
    for row in rows:
        previous = found.get(row.branch_id)
        # ``(doctor_id, branch_id)`` is unique, but a staff member may be assigned
        # to several doctors; keep the primary row when two disagree, so the
        # "default branch" answer cannot flip between two reads of the same data.
        if previous is None or (bool(row.is_primary) and not bool(previous.is_primary)):
            found[row.branch_id] = row
    return found


def _branch_dict(branch, *, source: str, is_primary: bool = False,
                 staff_branch_id: Optional[str] = None) -> dict:
    """One permitted branch as the API publishes it.

    The shape is a superset of ``BranchResponse`` (organization service), so
    ``GET /api/v1/me/branches`` keeps every field its existing callers read and
    gains the ones the picker needs (``is_primary``, ``source``,
    ``is_staff_branch``).
    """
    return {
        "id": branch.id,
        "organization_id": branch.organization_id,
        "name": branch.name,
        "code": branch.code,
        "address": branch.address or "",
        "phone": branch.phone,
        "status": branch.status or "active",
        "created_at": str(branch.created_at) if branch.created_at else "",
        "is_primary": bool(is_primary),
        "source": source,
        "is_staff_branch": bool(staff_branch_id) and branch.id == staff_branch_id,
    }


def permitted_branches(session, *, organization_id: str, role: str,
                       staff_branch_id: Optional[str] = None,
                       doctor_ids: Optional[Iterable[str]] = (),
                       organization_wide: bool = False) -> list[dict]:
    """The branches *this principal may choose to work in* — server-side only.

    ``organization_wide`` is the caller's already-decided answer for an
    organization-wide role (``org_admin`` / ``super_admin`` / ``platform.cross_org``);
    it is passed in rather than re-derived so this module never has to import the
    permission matrix and cannot disagree with the route that gated the request.

    An empty list is a real answer, not an error: a doctor with no active
    ``doctor_branches`` row and no branch on their staff record may work nowhere
    yet.  Callers must answer that honestly (no picker, and the scope helpers'
    existing 403 "branch scope required" on the reads) rather than defaulting to
    the organization.

    **A retired branch is not in the set (D-PICK-1, 2026-12-06).**  *Selection* is
    the question this function answers — "which branches may this person choose to
    work in" — and a branch an administrator has retired
    (``branches.status != 'active'``) is not an answer to it, for any role,
    organization-wide or not.  Two consequences, both wanted: the picker stops
    offering it, and ``POST /api/v1/staff/session/branch`` refuses it with the
    non-disclosing 404 because the switch validates against this set.  Reads of
    historical rows are **not** narrowed by this: they are scoped by the token and
    the scope helpers, which is why a retired branch's past stays readable.  An
    empty answer for a principal whose only branch was retired is the honest
    "choose an active operating branch" state the interface renders.
    """
    if organization_wide:
        rows = (session.query(Branch)
                .filter(Branch.organization_id == organization_id,
                        operating_only(Branch.status))
                .order_by(Branch.name.asc(), Branch.id.asc())
                .all())
        return [_branch_dict(branch, source=ORGANIZATION) for branch in rows]

    doctor_rows = (active_doctor_branches(session, doctor_ids, organization_id)
                   if role in MULTI_BRANCH_ROLES else {})
    wanted = set(doctor_rows)
    if staff_branch_id:
        wanted.add(str(staff_branch_id))
    if not wanted:
        return []
    rows = (session.query(Branch)
            .filter(Branch.organization_id == organization_id,
                    Branch.id.in_(sorted(wanted)),
                    operating_only(Branch.status))
            .order_by(Branch.name.asc(), Branch.id.asc())
            .all())
    out = []
    for branch in rows:
        assigned = doctor_rows.get(branch.id)
        out.append(_branch_dict(
            branch,
            source=DOCTOR_BRANCH if assigned is not None else STAFF_BRANCH,
            is_primary=bool(assigned.is_primary) if assigned is not None else False,
            staff_branch_id=staff_branch_id,
        ))
    return out


def permitted_branch_ids(session, **kwargs) -> set:
    """The permitted branches as a set of ids — the form the checks compare against."""
    return {row["id"] for row in permitted_branches(session, **kwargs)}


def branch_permitted(session, branch_id: str, **kwargs) -> bool:
    """True when *branch_id* is inside the principal's permitted set.

    A blank or unknown branch is ``False``, never an error: the caller turns that
    into the non-disclosing 404 (``.clinerules`` §3) and the denial is recorded.
    """
    target = str(branch_id or "").strip()
    if not target:
        return False
    return target in permitted_branch_ids(session, **kwargs)


def branch_in_organization(session, branch_id: Optional[str],
                           organization_id: Optional[str]) -> bool:
    """True when *branch_id* names a branch owned by *organization_id*.

    **The tenant boundary for a named branch (O-DRW03-2, 2026-12-04).**  Every
    read in the appointment service already filters on
    ``organization_id == auth.organization_id``, so another tenant's rows can
    never be returned — but a *named* branch of another organization was still
    answered with `200` and zeros, because ``require_branch_access`` returns for
    an ``org_admin`` before it looks at the branch at all.  An empty page is not
    a disclosure, yet it is not the answer ``.clinerules`` §3 asks for either:
    cross-tenant access must fail closed with the same **non-disclosing 404** an
    unknown identifier gets, so "the branch exists in some other tenant" and
    "there is no such branch" cannot be told apart.

    A blank branch is ``False`` — "no branch named" is a different question,
    answered by the scope helpers (organization-wide, or the caller's own
    branch), never a membership claim.
    """
    target = str(branch_id or "").strip()
    org = str(organization_id or "").strip()
    if not target or not org:
        return False
    return (session.query(Branch.id)
            .filter(Branch.id == target, Branch.organization_id == org)
            .first()) is not None


def require_organization_branch(session, organization_id: Optional[str],
                                branch_id: Optional[str]) -> None:
    """Refuse a *named* branch that is not one of the organization's own.

    Raises the non-disclosing **404** — never a 403, which would confirm that the
    identifier exists somewhere else (``.clinerules`` §3).  A blank branch passes:
    nothing was named, so there is nothing to check.
    """
    if branch_id and not branch_in_organization(session, branch_id, organization_id):
        raise HTTPException(404, "not found")
