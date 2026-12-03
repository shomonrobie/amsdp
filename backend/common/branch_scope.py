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

from .models import Branch, DoctorBranch

#: Source of a permitted branch, in the API payload.
ORGANIZATION = "organization"
DOCTOR_BRANCH = "doctor_branch"
STAFF_BRANCH = "staff"

#: Roles whose session may hold more than one branch.  ``doctor`` only — Q-3.
MULTI_BRANCH_ROLES = ("doctor",)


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
    """
    if organization_wide:
        rows = (session.query(Branch)
                .filter(Branch.organization_id == organization_id)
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
                    Branch.id.in_(sorted(wanted)))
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
