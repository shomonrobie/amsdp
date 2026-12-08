"""A booking lands in the branch whose slot was on screen (O-P3A6-22).

The defect this module pins down: the availability grid merged every schedule the
caller could read, so a time only branch B published appeared on branch A's
screen; posting that time then wrote an appointment **in branch B** while the
operator was working in branch A.  Two independent fallbacks caused it — the grid's
merge, and the booking route resolving the branch from the token instead of from
the slot that was clicked.

The screen half is covered by ``frontend/tests/appointment-branch-scope.test.mjs``.
The contract half (the payload field, the fail-closed order, the gated fallback) is
covered without a database by ``tests/test_appointment_branch_scope_contract.py``.
This module is the behavioural half, through the real HTTP surface and real rows:

* naming a branch the doctor does not publish in **refuses** (``422
  doctor_not_at_branch``) instead of borrowing another branch's schedule, and
  writes nothing anywhere;
* naming the branch the doctor does publish in files the appointment exactly there;
* a branch of another tenant is the non-disclosing ``404`` a foreign branch always
  produces — never a confirmation that it exists (``.clinerules`` §3);
* a caller that names **no** branch keeps the pre-feature resolution.  That is
  deliberate, not an oversight: the Q4 ``appointment.book_cross_branch`` grant is
  precisely a branch-scoped receptionist booking into a branch she did not name,
  and making every token branch strict would delete that path (its own module,
  ``test_cross_branch_capability.py``, still passes).

Runs against the dedicated test database (``_tools/amsdp_test_db_env.ps1``), never
the development database (``.clinerules`` §13.5).
"""

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_patient, ensure_schedule,
                                ensure_user, headers, load_app, purge_org)
from common.models import Appointment, AuditEvent

ORG = "bs-org"
BR_A = "bs-br-a"          # the operator's branch — the doctor publishes nothing here
BR_B = "bs-br-b"          # the only branch this doctor works in
DOC = "bs-doc"
PAT = "bs-pat"
RECP = "bs_recp"          # receptionist, branch-scoped to BR_A
ADM = "bs_adm"            # org_admin, may book into any branch of the tenant
OTHER_ORG = "bs-org2"
FOREIGN_BR = "bs-br-x"    # a branch of another tenant
DAY = "2031-07-07"


@pytest.fixture(scope="module")
def client():
    return TestClient(load_app("appointment"))


@pytest.fixture(autouse=True)
def _world(client):
    purge_org(ORG)
    purge_org(OTHER_ORG)
    ensure_org(ORG)
    ensure_org(OTHER_ORG)
    ensure_branch(BR_A, ORG)
    ensure_branch(BR_B, ORG)
    ensure_branch(FOREIGN_BR, OTHER_ORG)
    ensure_doctor(DOC, ORG, name="Dr. Two Branches", mobile="01700007001")
    ensure_patient(PAT, ORG, name="Branch Scope Patient", mobile="01700007002")
    # The doctor works in BR_B only.  BR_A published nothing for this doctor, which
    # is exactly the shape that used to be answered from BR_B.
    ensure_schedule(DOC, ORG, BR_B)
    ensure_user(RECP, "receptionist", ORG, BR_A)
    ensure_user(ADM, "org_admin", ORG, BR_A)
    yield
    purge_org(ORG)
    purge_org(OTHER_ORG)


def _book(client, user=ADM, branch_id=None, start="10:00"):
    payload = {"patient_id": PAT, "doctor_id": DOC, "appointment_date": DAY,
               "start_time": start}
    if branch_id is not None:
        payload["branch_id"] = branch_id
    return client.post("/api/v1/appointments", headers=headers(user), json=payload)


def _appointments():
    with db_session() as s:
        return s.query(Appointment).filter(
            Appointment.organization_id == ORG).all()


def _created_events():
    with db_session() as s:
        return s.query(AuditEvent).filter(
            AuditEvent.action == "appointment.created",
            AuditEvent.organization_id == ORG).all()


class TestNamingABranchThatPublishedNothing:
    def test_the_booking_is_refused_rather_than_borrowed(self, client):
        before = len(_created_events())
        response = _book(client, branch_id=BR_A)
        assert response.status_code == 422, response.text
        assert "doctor_not_at_branch" in response.json()["detail"]
        # Nothing written anywhere: no row, and no creation event appended.  The
        # audit trail is append-only and outlives ``purge_org`` (§3), so this
        # compares a count instead of demanding an empty table.
        assert _appointments() == []
        assert len(_created_events()) == before

    def test_the_refusal_says_which_step_to_take_next(self, client):
        detail = _book(client, branch_id=BR_A).json()["detail"]
        assert "pick another doctor or branch" in detail, (
            "a wrong-branch refusal must not read like a full slot")

    def test_a_slot_the_other_branch_publishes_is_not_booked_under_this_one(
            self, client):
        """The reported shape: a time offered by BR_B, submitted for BR_A."""
        for start in ("09:00", "10:00", "16:00"):
            response = _book(client, branch_id=BR_A, start=start)
            assert response.status_code == 422, (start, response.text)
        assert _appointments() == []


class TestNamingTheBranchTheDoctorWorksIn:
    def test_the_appointment_is_filed_there(self, client):
        response = _book(client, branch_id=BR_B)
        assert response.status_code == 201, response.text
        body = response.json()
        assert body["branch_id"] == BR_B
        rows = _appointments()
        assert [row.id for row in rows] == [body["id"]]
        assert rows[0].branch_id == BR_B
        assert _created_events()[-1].branch_id == BR_B


class TestABranchOfAnotherTenant:
    def test_it_is_not_found_and_never_confirmed(self, client):
        response = _book(client, branch_id=FOREIGN_BR)
        assert response.status_code == 404, response.text
        assert response.json()["detail"] == "branch not found", (
            "the answer must not distinguish 'another tenant' from 'does not "
            "exist' (§3 non-disclosure)")
        assert _appointments() == []


class TestACallerThatNamesNoBranch:
    def test_the_pre_feature_resolution_still_applies(self, client):
        """Deliberate back-compatibility, not a leftover (owner decision Q4).

        An organization-wide caller that names no branch gets the previous
        behaviour: the token's branch first, then any branch it may book into.
        The grid always names the branch, so the defective flow is the strict one.
        """
        response = _book(client)
        assert response.status_code == 201, response.text
        assert response.json()["branch_id"] == BR_B, (
            "the only branch with a published schedule still answers when nobody "
            "asked for a particular one")

    def test_a_branch_scoped_caller_without_the_grant_is_still_refused(self, client):
        """The fallback is reachability-gated, so naming nothing is not a bypass."""
        response = _book(client, user=RECP)
        assert response.status_code == 422, response.text
        assert _appointments() == []
