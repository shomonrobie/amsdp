"""Resolve a caller's reach over the doctor directory (P-DRS-1…P-DRS-3).

BR §8.5 requires the doctor-assignment scope to be enforced **in addition to**
the role permission, on reads as much as on writes; DR-SCOPE-01 did that and left
one product question open — whether a doctor should see their colleagues at all.
The Product Owner answered it on 2026-12-02 (P-DRS-3): the directory is
administrator-configurable, with ``own_profile_only`` as the default and
``branch_directory_read_only`` as the opt-in.

This module is the single place that turns that policy into *doctor ids*, so the
list, the detail, the photo, the speciality and the branch reads of the doctor
service cannot drift apart:

* ``None`` — no doctor confinement applies (every non-clinical role: the front
  desk and administrators keep the directory they need to book and curate);
* ``[]``   — the caller is a doctor/assistant with **no** active assignment.
  Reads fail closed instead of falling back to the whole organization;
* ``[ids…]`` — confine every read to these doctors.

Rules, in full
--------------
``assistant``  — the doctor(s) the assistant is assigned to (``PO-RBAC-01``).
                 **Unchanged by the visibility mode**: an assistant works for a
                 named doctor, and the Product Owner required that scope to stay
                 as it is.

``doctor``     — their own record; and, only when the organization has switched
                 to ``branch_directory_read_only`` **and** the caller's token
                 carries a branch **and** the caller has a doctor record, the
                 doctors with an active assignment to that same branch of that
                 same organization.  Another branch is never included, another
                 organization is never queried, and an unassigned doctor still
                 reads nothing.

Everyone else — ``None``; the tenant filter in the calling query is what bounds
them, exactly as before this change.

The caller's branch comes from the **token** (``AuthContext.branch_id``), never
from the request, so no query parameter can widen the directory.  A request may
only narrow it, and a row outside it is answered with the same non-disclosing
``404`` as an id that does not exist (`.clinerules` §3).
"""

from typing import Optional

from common import doctor_directory as policy
from common.models import Branch, Doctor, DoctorBranch, Organization


def organization_config(session, organization_id: str) -> dict:
    """The organization's ``config`` JSON, or ``{}``.

    Missing row and missing key are the same answer: the caller's policy then
    resolves to the default, which is fail-safe.
    """
    org = session.query(Organization).filter(
        Organization.id == organization_id).first()
    return (org.config if org is not None else None) or {}


def own_doctor_ids(auth) -> list[str]:
    """The doctor records this principal *is* (from the token, never the body)."""
    return list(getattr(auth, "assigned_doctor_ids", None) or [])


def branch_colleague_ids(session, auth) -> list[str]:
    """Doctors actively assigned to the caller's own branch of its own tenant.

    Both joins are organization-filtered, so a stray ``doctor_branches`` row
    pointing at another tenant's branch cannot leak a doctor across a tenant
    boundary — and the branch is the token's branch, not one the request named.
    """
    branch_id = getattr(auth, "branch_id", None)
    if not branch_id:
        return []
    rows = session.query(DoctorBranch.doctor_id).join(
        Doctor, Doctor.id == DoctorBranch.doctor_id,
    ).join(
        Branch, Branch.id == DoctorBranch.branch_id,
    ).filter(
        Doctor.organization_id == auth.organization_id,
        Branch.organization_id == auth.organization_id,
        DoctorBranch.branch_id == branch_id,
        DoctorBranch.status == "active",
    ).all()
    return sorted({row[0] for row in rows if row[0]})


def scope_ids(session, auth, org_config=None) -> Optional[list[str]]:
    """The three-state doctor scope for this caller (see the module docstring).

    *org_config* may be passed by a caller that already loaded the organization
    row (the directory list does, once); otherwise it is read here — and only
    for a doctor, because no other role's answer depends on the policy.
    """
    from common.permissions import DOCTOR_SCOPED_ROLES
    role = getattr(auth, "role", "")
    if role not in DOCTOR_SCOPED_ROLES:
        return None

    own = own_doctor_ids(auth)
    if role in ("assistant", "floor_assistant", "doctor_assistant"):
        # P-DRS-3: unchanged.  The mode decides what a *doctor* may browse; an
        # assistant's reach is the doctor(s) in its scope — the assigned
        # doctor(s), or (VS-05) the doctors operating on the floor — full stop.
        return own

    if not own:
        # Fail closed: a staff account with the doctor role but no doctor record
        # is not a doctor in this facility, whatever the organization's
        # directory mode says.
        return []

    if org_config is None:
        org_config = organization_config(session, auth.organization_id)
    if not policy.branch_directory_enabled(org_config):
        return own
    return sorted(set(own) | set(branch_colleague_ids(session, auth)))


def may_view_doctor(session, auth, doctor_id: str, org_config=None) -> bool:
    """True when *doctor_id* is inside the caller's doctor-directory scope.

    The single-record form of :func:`scope_ids`, used by ``scoped_doctor`` so the
    detail, photo, speciality and branch reads of the doctor service all answer
    an out-of-scope id exactly like a missing one.
    """
    scope = scope_ids(session, auth, org_config)
    return scope is None or (bool(doctor_id) and doctor_id in scope)


def present(payload: dict, auth) -> dict:
    """The caller-safe form of one serialised doctor record.

    Applies the sensitive-field rule of ``common.doctor_directory`` to whatever
    ``doctor_dict`` produced, so one redaction reaches the list, the detail and
    every other reader.
    """
    return policy.redact_for_caller(
        payload, getattr(auth, "role", ""), own_doctor_ids(auth))
