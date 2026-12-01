"""``purge_org`` really removes a doctor assignment — O-MP33-6, against PostgreSQL.

``tests/test_purge_org_contract.py`` proves the helper *says* the right thing; a
source-level guard cannot prove the delete executes, is foreign-key safe, or
stays inside its organization.  These three tests do, on a real database:

* an assignment written for the organization is gone after ``purge_org``;
* an assignment belonging to **another** organization is untouched — the purge
  is scoped, not global;
* the capability grants that were already purged still are, so the new delete
  did not disturb the rows beside it.

Each test builds its own throwaway organization (``support.uniq``) and removes
every row it created, in foreign-key order, so a shared development database is
left as it was found.

**Blocked status.** These tests need PostgreSQL (environment item **B-5**).
Where no database is reachable they fail at setup — they are *not* skipped,
because a skipped test would let a report claim a coverage it does not have.
This is why the module is unexecuted on the Windows workstation
(``.clinerules`` §13.5) and runs on CI, which owns the PostgreSQL service.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from common.database import SessionFactory
from common.models import (Branch, Doctor, Organization, QueueEntry,
                           StaffCapabilityGrant, StaffDoctorAssignment,
                           StaffUser)

import amsdp_test_support as support


def _seed(org: str) -> dict:
    """Create the rows a purge is supposed to remove, and nothing else."""
    branch = support.uniq("purge-br")
    doctor = support.uniq("purge-doc")
    support.ensure_org(org)
    support.ensure_branch(branch, org)
    support.ensure_doctor(doctor, org)
    user_id = support.ensure_user(support.uniq("purge-user"), "receptionist",
                                  org, branch)
    with SessionFactory() as s:
        s.add(StaffDoctorAssignment(
            id=support.uniq("purge-asg"), staff_user_id=user_id,
            doctor_id=doctor, organization_id=org, status="active"))
        s.add(StaffCapabilityGrant(
            id=support.uniq("purge-grant"), staff_user_id=user_id,
            organization_id=org, capability="queue.view", granted_by=user_id))
        s.commit()
    return {"org": org, "branch": branch, "doctor": doctor, "user_id": user_id}


def _teardown(rows: dict) -> None:
    """Remove every reference row this module created, child first."""
    with SessionFactory() as s:
        s.query(StaffDoctorAssignment).filter(
            StaffDoctorAssignment.organization_id == rows["org"]).delete(
            synchronize_session=False)
        s.query(StaffCapabilityGrant).filter(
            StaffCapabilityGrant.organization_id == rows["org"]).delete(
            synchronize_session=False)
        s.query(QueueEntry).filter(
            QueueEntry.organization_id == rows["org"]).delete(
            synchronize_session=False)
        s.query(StaffUser).filter(StaffUser.id == rows["user_id"]).delete(
            synchronize_session=False)
        s.query(Doctor).filter(Doctor.organization_id == rows["org"]).delete(
            synchronize_session=False)
        s.query(Branch).filter(Branch.organization_id == rows["org"]).delete(
            synchronize_session=False)
        s.query(Organization).filter(Organization.id == rows["org"]).delete(
            synchronize_session=False)
        s.commit()


def _count(model, org: str) -> int:
    with SessionFactory() as s:
        return s.query(model).filter(model.organization_id == org).count()


def test_purge_org_removes_the_doctor_assignment():
    """The row O-MP33-6 named is gone after a purge, and the grant beside it too."""
    org = support.uniq("purge-org")
    rows = _seed(org)
    try:
        assert _count(StaffDoctorAssignment, org) == 1
        assert _count(StaffCapabilityGrant, org) == 1
        support.purge_org(org)
        assert _count(StaffDoctorAssignment, org) == 0, (
            "purge_org left a doctor assignment behind: the next test in this "
            "organization would inherit a scope it never asked for")
        assert _count(StaffCapabilityGrant, org) == 0, (
            "the capability-grant purge regressed while adding the assignment one")
    finally:
        _teardown(rows)


def test_the_purge_leaves_another_organizations_assignment_alone():
    """A purge is scoped to the organization it is given — never global.

    This is the property that makes the helper safe to call from a shared
    database at all, and the one a careless `query(Model).delete()` would break
    silently.
    """
    mine = support.uniq("purge-org")
    other = support.uniq("purge-org")
    my_rows = _seed(mine)
    other_rows = _seed(other)
    try:
        support.purge_org(mine)
        assert _count(StaffDoctorAssignment, mine) == 0
        assert _count(StaffDoctorAssignment, other) == 1, (
            "purge_org deleted an assignment outside the organization it was "
            "given")
    finally:
        _teardown(my_rows)
        _teardown(other_rows)


def test_the_purge_keeps_the_reference_rows_the_audit_trail_needs():
    """The doctor, the staff user and the organization survive their own purge."""
    org = support.uniq("purge-org")
    rows = _seed(org)
    try:
        support.purge_org(org)
        with SessionFactory() as s:
            assert s.query(Doctor).filter(
                Doctor.id == rows["doctor"]).first() is not None
            assert s.query(StaffUser).filter(
                StaffUser.id == rows["user_id"]).first() is not None
            assert s.query(Organization).filter(
                Organization.id == org).first() is not None
    finally:
        _teardown(rows)

