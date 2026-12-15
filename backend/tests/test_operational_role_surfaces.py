"""VS-05 — operational role surfaces: receptionist, floor assistant, doctor assistant.

Six criteria (`VS-05` P7), each proved against the mechanism that makes it true:

1. With reception disabled for an organisation the receptionist capability is
   refused **server-side** and the login payload tells the UI not to offer it.
2. A branch-scoped receptionist cannot act on another branch: `404` plus a
   recorded denial.
3. A floor assistant's result set contains only the doctors operating on its
   floor — checked as a *set*, not as a UI condition.
4. A doctor assistant cannot act for any other doctor: one negative test per
   action it holds (appointment read, check-in, queue view, queue recover).
5. None of the three holds a clinical-record capability; a denied write is
   audited.
6. Reassigning any of them leaves the prior assignment readable in history.

Database safety: uses `purge_org` and therefore runs only against the dedicated
test database (`AMSDP_TEST_MODE`/`_TARGET`/`_CONFIRM`), never `amsdp`
(`.clinerules` §13.5).  Unfixed open items (`Q-3`, `Q-5`, `D-PICK-1`,
`VS-04-FU-02`, `M-12`/`Q-C` legacy `assistant` mapping) are untouched here.
"""

import time
import uuid
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from amsdp_test_support import (db_session, ensure_branch, ensure_doctor,
                                ensure_org, ensure_patient, ensure_user,
                                headers, load_app, purge_org)
from common.denial_audit import DENIAL_ACTION
from common.models import (Appointment, AuditEvent, FacilityFloor, QueueEntry,
                           Schedule, ScheduleSession, StaffMembership,
                           StaffRoleAssignment, StaffRoleAssignmentHistory,
                           StaffUser)
from common.permissions import PERMISSIONS, check

identity_client = TestClient(load_app("identity"))
organization_client = TestClient(load_app("organization"))
appointment_client = TestClient(load_app("appointment"))
queuing_client = TestClient(load_app("queuing"))
patient_client = TestClient(load_app("patient"))

ORG = "vs05-org"
ORG_B = "vs05-org-b"
B1 = "vs05-branch-1"
B2 = "vs05-branch-2"
BB = "vs05-branch-b"

FLOOR_1 = "vs05-floor-1"
FLOOR_2 = "vs05-floor-2"
FLOOR_B2 = "vs05-floor-b2"
FLOOR_FOREIGN = "vs05-floor-foreign"

DOC_A = "vs05-doc-a"
DOC_B = "vs05-doc-b"
DOC_C = "vs05-doc-c"

ADMIN = "vs05_org_admin"
RECP = "vs05_receptionist"
FLOOR_ASST = "vs05_floor_asst"
DOC_ASST = "vs05_doctor_asst"

PATIENT = "vs05-pat"
PASSWORD = "testpass123"
TODAY = date.today()
DENIAL_SETTLE_SECONDS = 3.0
DENIAL_POLL_SECONDS = 0.02


def _session_for(doctor_id: str, floor_id: str) -> None:
    """An active clinic session for *doctor_id* on *floor_id* at branch B1."""
    with db_session() as s:
        sched = s.query(Schedule).filter(
            Schedule.doctor_id == doctor_id,
            Schedule.organization_id == ORG).first()
        if sched is None:
            sched = Schedule(id=f"sched-{doctor_id}", doctor_id=doctor_id,
                             organization_id=ORG, branch_id=B1, status="active",
                             slot_templates=[])
            s.add(sched)
            s.flush()
        sess_id = f"vs05-sess-{doctor_id}"
        row = s.query(ScheduleSession).filter(
            ScheduleSession.id == sess_id).first()
        if row is None:
            row = ScheduleSession(
                id=sess_id, organization_id=ORG, branch_id=B1,
                schedule_id=sched.id, doctor_id=doctor_id, day_of_week=0,
                start_time="09:00", end_time="17:00", floor_id=floor_id,
                slot_duration_minutes=15, max_patients=1, status="active")
            s.add(row)
        row.branch_id = B1
        row.floor_id = floor_id
        row.status = "active"
        s.commit()


def _assign(user_id: str, *, role: str, branch_id: str = B1,
            floor_id: str = None, doctor_id: str = None) -> None:
    """One active assignment row for the fixture user (rebuilt each run)."""
    with db_session() as s:
        s.query(StaffRoleAssignment).filter(
            StaffRoleAssignment.staff_user_id == user_id).delete(
                synchronize_session=False)
        s.query(StaffRoleAssignmentHistory).filter(
            StaffRoleAssignmentHistory.staff_user_id == user_id).delete(
                synchronize_session=False)
        s.add(StaffRoleAssignment(
            id=str(uuid.uuid4()), staff_user_id=user_id,
            organization_id=ORG, branch_id=branch_id,
            scope_type=("doctor" if doctor_id else
                        "floor" if floor_id else "branch"),
            doctor_id=doctor_id, floor_id=floor_id, role=role,
            effective_from=datetime.now(timezone.utc) - timedelta(days=1),
            status="active", occupies_slot=True, created_by="vs05-fixture"))
        s.commit()


@pytest.fixture(scope="module", autouse=True)
def world():
    ensure_org(ORG)
    ensure_org(ORG_B)
    ensure_branch(B1, ORG)
    ensure_branch(B2, ORG)
    ensure_branch(BB, ORG_B)
    for floor_id, branch_id, org_id, code in (
            (FLOOR_1, B1, ORG, "F1"), (FLOOR_2, B1, ORG, "F2"),
            (FLOOR_B2, B2, ORG, "F3"), (FLOOR_FOREIGN, BB, ORG_B, "F1")):
        with db_session() as s:
            if s.query(FacilityFloor).filter(
                    FacilityFloor.id == floor_id).first() is None:
                s.add(FacilityFloor(id=floor_id, organization_id=org_id,
                                    branch_id=branch_id, name=floor_id,
                                    code=code))
                s.commit()
    ensure_doctor(DOC_A, ORG, name="Dr A", mobile="01700000501")
    ensure_doctor(DOC_B, ORG, name="Dr B", mobile="01700000502")
    ensure_doctor(DOC_C, ORG, name="Dr C", mobile="01700000503")
    for doc, floor_id in ((DOC_A, FLOOR_1), (DOC_B, FLOOR_2), (DOC_C, FLOOR_1)):
        _session_for(doc, floor_id)
    ensure_patient(PATIENT, ORG)
    ensure_user(ADMIN, "org_admin", ORG)
    recp_id = ensure_user(RECP, "receptionist", ORG, B1)
    floor_id_user = ensure_user(FLOOR_ASST, "floor_assistant", ORG, B1)
    doc_asst_id = ensure_user(DOC_ASST, "doctor_assistant", ORG, B1)
    _assign(recp_id, role="receptionist")
    _assign(floor_id_user, role="floor_assistant", floor_id=FLOOR_1)
    _assign(doc_asst_id, role="doctor_assistant", floor_id=FLOOR_1,
            doctor_id=DOC_A)
    yield
    with db_session() as s:
        user_ids = [row[0] for row in s.query(StaffUser.id).filter(
            StaffUser.username.like("vs05_%")).all()]
        if user_ids:
            s.query(StaffRoleAssignmentHistory).filter(
                StaffRoleAssignmentHistory.staff_user_id.in_(user_ids)).delete(
                    synchronize_session=False)
            s.query(StaffRoleAssignment).filter(
                StaffRoleAssignment.staff_user_id.in_(user_ids)).delete(
                    synchronize_session=False)
            s.query(StaffMembership).filter(
                StaffMembership.staff_user_id.in_(user_ids)).delete(
                    synchronize_session=False)
        s.commit()
    purge_org(ORG)
    purge_org(ORG_B)


def _appointment(appt_id: str, doctor_id: str, *, status: str = "BOOKED") -> str:
    with db_session() as s:
        if s.query(Appointment).filter(Appointment.id == appt_id).first() is None:
            s.add(Appointment(
                id=appt_id, organization_id=ORG, branch_id=B1,
                patient_id=PATIENT, doctor_id=doctor_id,
                appointment_date=TODAY, start_time="09:00",
                appointment_type="scheduled", booking_source="reception",
                status=status))
            s.commit()
    return appt_id


def _queue_entry(entry_id: str, doctor_id: str, *, status: str = "skipped") -> str:
    with db_session() as s:
        if s.query(QueueEntry).filter(QueueEntry.id == entry_id).first() is None:
            s.add(QueueEntry(
                id=entry_id, organization_id=ORG, branch_id=B1,
                doctor_id=doctor_id, date=TODAY, position=1, token="T-1",
                patient_id=PATIENT, status=status))
            s.commit()
    return entry_id


def _denials() -> int:
    with db_session() as s:
        return s.query(AuditEvent).filter(
            AuditEvent.action == DENIAL_ACTION,
            AuditEvent.organization_id == ORG).count()


def _wait_for_denial(previous: int) -> int:
    deadline = time.time() + DENIAL_SETTLE_SECONDS
    count = _denials()
    while count <= previous and time.time() < deadline:
        time.sleep(DENIAL_POLL_SECONDS)
        count = _denials()
    return count


def _set_reception(enabled: bool) -> dict:
    response = organization_client.put(
        f"/api/v1/orgs/{ORG}/reception-config",
        json={"enabled": enabled}, headers=headers(ADMIN))
    assert response.status_code == 200, response.text
    return response.json()


# ---------------------------------------------------------------------------
# Criterion 1 — reception disabled refuses the capability server-side
# ---------------------------------------------------------------------------

def test_reception_disabled_refuses_the_receptionist_capability_server_side():
    _appointment("vs05-appt-recp", DOC_A)
    try:
        assert _set_reception(False)["reception"]["enabled"] is False

        denied = appointment_client.get(
            f"/api/v1/appointments?date={TODAY.isoformat()}",
            headers=headers(RECP))
        assert denied.status_code == 403, denied.text
        assert denied.json()["detail"] == "insufficient permissions"

        # an authorised role in the same organisation still reads
        still = appointment_client.get(
            f"/api/v1/appointments?date={TODAY.isoformat()}",
            headers=headers(ADMIN))
        assert still.status_code == 200, still.text

        # the browser is told, so the mirror withholds the controls
        login = identity_client.post(
            "/api/v1/staff/login",
            json={"username": RECP, "password": PASSWORD})
        assert login.status_code == 200, login.text
        assert login.json()["user"]["reception_enabled"] is False

        # a receptionist cannot switch reception back on
        refused = organization_client.put(
            f"/api/v1/orgs/{ORG}/reception-config",
            json={"enabled": True}, headers=headers(RECP))
        assert refused.status_code == 403
    finally:
        assert _set_reception(True)["reception"]["enabled"] is True

    restored = appointment_client.get(
        f"/api/v1/appointments?date={TODAY.isoformat()}",
        headers=headers(RECP))
    assert restored.status_code == 200, restored.text


def test_reception_config_is_default_enabled_and_only_org_admin_may_write():
    read = organization_client.get(
        f"/api/v1/orgs/{ORG}/reception-config", headers=headers(RECP))
    assert read.status_code == 200, read.text
    assert read.json()["reception"]["enabled"] is True

    ensure_user("vs05_branch_admin", "branch_admin", ORG, B1)
    refused = organization_client.put(
        f"/api/v1/orgs/{ORG}/reception-config",
        json={"enabled": False}, headers=headers("vs05_branch_admin"))
    assert refused.status_code == 403, refused.text

    foreign = organization_client.put(
        f"/api/v1/orgs/{ORG_B}/reception-config",
        json={"enabled": False}, headers=headers(ADMIN))
    assert foreign.status_code == 404, "a foreign tenant is non-disclosing"


# ---------------------------------------------------------------------------
# Criterion 2 — a branch-scoped receptionist cannot act on another branch
# ---------------------------------------------------------------------------

def test_a_branch_scoped_receptionist_cannot_act_on_another_branch():
    before = _denials()
    response = appointment_client.get(
        f"/api/v1/appointments?date={TODAY.isoformat()}&branch_id={B2}",
        headers=headers(RECP))
    assert response.status_code == 404, response.text
    assert response.json()["detail"] == "not found"
    assert _wait_for_denial(before) > before, (
        "the cross-branch refusal is recorded, never swallowed")


# ---------------------------------------------------------------------------
# Criterion 3 — a floor assistant's result set is its floor, as a set
# ---------------------------------------------------------------------------

def test_a_floor_assistant_sees_only_the_doctors_on_its_floor_as_a_set():
    _appointment("vs05-appt-a", DOC_A)
    _appointment("vs05-appt-c", DOC_C)
    _appointment("vs05-appt-b", DOC_B)
    response = appointment_client.get(
        f"/api/v1/appointments?date={TODAY.isoformat()}",
        headers=headers(FLOOR_ASST))
    assert response.status_code == 200, response.text
    doctors = {row["doctor_id"] for row in response.json()}
    assert doctors == {DOC_A, DOC_C}, doctors
    assert DOC_B not in doctors

    outside = appointment_client.get(
        f"/api/v1/appointments?date={TODAY.isoformat()}&doctor_id={DOC_B}",
        headers=headers(FLOOR_ASST))
    assert outside.status_code == 404, outside.text


# ---------------------------------------------------------------------------
# Criterion 4 — a doctor assistant acts for its one doctor and nobody else
# ---------------------------------------------------------------------------

def test_a_doctor_assistant_cannot_act_for_any_other_doctor():
    own = _appointment("vs05-appt-own", DOC_A)
    other = _appointment("vs05-appt-other", DOC_B)
    _queue_entry("vs05-q-other", DOC_B)

    # appointment.read — the list is confined to the assigned doctor
    listing = appointment_client.get(
        f"/api/v1/appointments?date={TODAY.isoformat()}",
        headers=headers(DOC_ASST))
    assert listing.status_code == 200, listing.text
    assert {row["doctor_id"] for row in listing.json()} == {DOC_A}
    assert own, "the assigned doctor's appointment exists"

    # appointment.read naming another doctor — non-disclosing 404
    named = appointment_client.get(
        f"/api/v1/appointments?date={TODAY.isoformat()}&doctor_id={DOC_B}",
        headers=headers(DOC_ASST))
    assert named.status_code == 404, named.text

    # appointment.check_in — another doctor's appointment is not found
    checkin = appointment_client.post(
        f"/api/v1/appointments/{other}/check-in",
        json={"status": "CHECKED_IN"}, headers=headers(DOC_ASST))
    assert checkin.status_code == 404, checkin.text

    # queue.view — another doctor's queue is not found
    queue = queuing_client.get(
        f"/api/v1/queue?doctor_id={DOC_B}&date={TODAY.isoformat()}",
        headers=headers(DOC_ASST))
    assert queue.status_code == 404, queue.text

    # queue.recover — another doctor's entry is not found
    recover = queuing_client.post(
        "/api/v1/queue/vs05-q-other/recover", json={},
        headers=headers(DOC_ASST))
    assert recover.status_code == 404, recover.text


# ---------------------------------------------------------------------------
# Criterion 5 — none of the three holds a clinical capability; denials audited
# ---------------------------------------------------------------------------

CLINICAL_PROBES = ("patient.clinical.read", "patient.clinical.write",
                   "patient.clinical.note", "clinical.read", "patient.notes")


def test_no_operational_role_holds_a_clinical_capability():
    for role in ("receptionist", "floor_assistant", "doctor_assistant",
                 "assistant"):
        for capability in CLINICAL_PROBES:
            assert check(capability, role) is False, (role, capability)
        assert not [p for p in PERMISSIONS[role]
                    if p.startswith("patient.clinical")], role
    for role, caps in PERMISSIONS.items():
        assert not [p for p in caps if p.startswith("patient.clinical")], role


def test_a_denied_write_by_any_of_the_three_is_audited():
    from common.models import Patient
    for username in (RECP, FLOOR_ASST, DOC_ASST):
        before = _denials()
        response = patient_client.patch(
            f"/api/v1/patients/{PATIENT}", json={"name": "Changed"},
            headers=headers(username))
        assert response.status_code == 403, (username, response.text)
        assert _wait_for_denial(before) > before, username
    with db_session() as s:
        patient = s.query(Patient).filter(Patient.id == PATIENT).one()
        assert patient.name == "Test Patient", "the write was refused, not applied"


# ---------------------------------------------------------------------------
# Criterion 6 — reassignment keeps the prior assignment readable in history
# ---------------------------------------------------------------------------

def _invite(role: str, *, branch_id: str = B1, floor_id: str = None,
            doctor_id: str = None):
    body = {"username": f"vs05_staff_{uuid.uuid4().hex[:8]}",
            "display_name": "VS-05 Staff", "role": role,
            "branch_id": branch_id, "locale": "bn"}
    if floor_id:
        body["floor_id"] = floor_id
    if doctor_id:
        body["doctor_id"] = doctor_id
    return identity_client.post("/api/v1/staff/invitations", json=body,
                                headers=headers(ADMIN))


def test_each_role_requires_its_approved_scope():
    no_floor = _invite("floor_assistant")
    assert no_floor.status_code == 422, no_floor.text

    no_doctor = _invite("doctor_assistant", floor_id=FLOOR_1)
    assert no_doctor.status_code == 422, no_doctor.text

    # a floor of another branch of the same organisation
    other_branch = _invite("floor_assistant", branch_id=B1, floor_id=FLOOR_B2)
    assert other_branch.status_code == 422, other_branch.text

    # a floor of another organisation is the non-disclosing 404
    foreign = _invite("floor_assistant", branch_id=B1, floor_id=FLOOR_FOREIGN)
    assert foreign.status_code == 404, foreign.text

    ok_floor = _invite("floor_assistant", floor_id=FLOOR_1)
    assert ok_floor.status_code == 202, ok_floor.text
    assert ok_floor.json()["floor_id"] == FLOOR_1

    ok_doc = _invite("doctor_assistant", floor_id=FLOOR_1, doctor_id=DOC_A)
    assert ok_doc.status_code == 202, ok_doc.text
    assert ok_doc.json()["doctor_id"] == DOC_A


def test_reassigning_any_of_the_three_keeps_the_prior_assignment_readable():
    cases = (
        ("receptionist", {},
         {"role": "floor_assistant", "branch_id": B1, "floor_id": FLOOR_1}),
        ("floor_assistant", {"floor_id": FLOOR_1},
         {"role": "doctor_assistant", "branch_id": B1, "floor_id": FLOOR_1,
          "doctor_id": DOC_A}),
        ("doctor_assistant", {"floor_id": FLOOR_1, "doctor_id": DOC_A},
         {"role": "receptionist", "branch_id": B1}),
    )
    for role, scope, successor in cases:
        invite = _invite(role, **scope)
        assert invite.status_code == 202, (role, invite.text)
        accepted = identity_client.post(
            "/api/v1/staff/invitations/accept",
            json={"token": invite.json()["invitation_token"],
                  "password": PASSWORD})
        assert accepted.status_code == 201, (role, accepted.text)
        user_id = accepted.json()["user_id"]

        when = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        scheduled = identity_client.post(
            f"/api/v1/staff/users/{user_id}/role-assignments",
            json={**successor, "effective_from": when,
                  "reason": "VS-05 reassignment"},
            headers=headers(ADMIN))
        assert scheduled.status_code == 201, (role, scheduled.text)

        listed = identity_client.get(
            f"/api/v1/staff/users/{user_id}/role-assignments",
            headers=headers(ADMIN))
        assert listed.status_code == 200, (role, listed.text)
        body = listed.json()
        states = [(row["role"], row["status"]) for row in body["assignments"]]
        assert (role, "active") in states, (role, states)
        assert (successor["role"], "scheduled") in states, (role, states)
        prior = [row for row in body["assignments"] if row["role"] == role][0]
        assert prior["effective_to"] is None
        actions = [row["action"] for row in body["history"]]
        assert "created" in actions and "activated" in actions, (role, actions)
        assert body["effective_role"] == role, "a future row is never early"


# ---------------------------------------------------------------------------
# PO closure — AMSDP-PO-VS05-CLOSURE-01 (2026-12-15): POB-36 and POB-37
# ---------------------------------------------------------------------------

def test_pob36_doctor_read_is_granted_to_both_assistant_roles_within_doctor_scope():
    doctor_client = TestClient(load_app("doctor"))
    for role in ("floor_assistant", "doctor_assistant"):
        assert check("doctor.read", role) is True, role
        assert check("doctor.manage", role) is False, role
        assert check("doctor.*", role) is False, role
        assert check("patient.clinical.read", role) is False, role

    floor_ids = {row["id"] for row in doctor_client.get(
        "/api/v1/doctors", headers=headers(FLOOR_ASST)).json()["items"]}
    assert floor_ids == {DOC_A, DOC_C}, floor_ids
    assert doctor_client.get(
        f"/api/v1/doctors/{DOC_B}",
        headers=headers(FLOOR_ASST)).status_code == 404

    asst_ids = {row["id"] for row in doctor_client.get(
        "/api/v1/doctors", headers=headers(DOC_ASST)).json()["items"]}
    assert asst_ids == {DOC_A}, asst_ids
    for hidden in (DOC_B, DOC_C):
        assert doctor_client.get(
            f"/api/v1/doctors/{hidden}",
            headers=headers(DOC_ASST)).status_code == 404, hidden

    # doctor.read is a read: the write route needs doctor.* and is refused
    write = doctor_client.patch(
        f"/api/v1/doctors/{DOC_A}", json={"name": "Changed"},
        headers=headers(FLOOR_ASST))
    assert write.status_code == 403, write.text


def test_pob37_reception_defaults_enabled_and_the_org_admin_can_disable_it():
    current = organization_client.get(
        f"/api/v1/orgs/{ORG}/reception-config", headers=headers(FLOOR_ASST))
    assert current.status_code == 200, current.text
    assert current.json()["reception"]["enabled"] is True

    # only an organisation administrator holds org.manage
    for username in (RECP, FLOOR_ASST, DOC_ASST):
        refused = organization_client.put(
            f"/api/v1/orgs/{ORG}/reception-config",
            json={"enabled": False}, headers=headers(username))
        assert refused.status_code == 403, (username, refused.text)

    try:
        assert _set_reception(False)["reception"]["enabled"] is False
        seen = organization_client.get(
            f"/api/v1/orgs/{ORG}/reception-config", headers=headers(ADMIN))
        assert seen.json()["reception"]["enabled"] is False
    finally:
        assert _set_reception(True)["reception"]["enabled"] is True
