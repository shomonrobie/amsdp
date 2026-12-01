"""MP-09 / BR §28 — priority management, end to end against a real database.

What these tests prove (when PostgreSQL is available)
-----------------------------------------------------
* An authorised member of staff assigns and removes priority; the entry moves to
  the end of the priority block, every row that shifts gets a position history
  entry and a ``queue.reposition`` audit row, and the assignment itself leaves one
  ``queue.priority.assign`` row with actor, reason and before/after values.
* The capability is the matrix's ``queue.reorder``: a receptionist may, a doctor
  may not, and the refusal is recorded once as ``queue.priority.denied``.
* The organization comes from the token — a foreign entry id is a non-disclosing
  404, and so is an entry in another branch of the *same* tenant.
* A reason is required and bounded; an invalid one changes nothing.
* The appointment, its slot and its token are untouched by a priority change.
* Two concurrent assignments leave a unique, still-ordered queue.
* ``flag_only`` records the flag and moves nobody.
* The public board and the staff list agree, because both read ``position``.

Fixture convention follows ``test_display_admin.py``: rows are written straight to
the database and the routes are driven through ``TestClient``, because the
acceptance criteria are about what the server stores and answers.

**Blocked status.** These tests need PostgreSQL (environment item **B-5**). Where
no database is reachable they fail at fixture setup — they are *not* skipped,
because a skipped test would let the report claim a coverage it does not have.
"""
import os
import sys
import threading
import time
import traceback

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient

from common.database import SessionFactory
from common.models import (Appointment, AuditEvent, Doctor, DoctorBranch,
                           Organization, Patient, QueueEntry,
                           StaffCapabilityGrant, StaffDoctorAssignment,
                           StaffUser)
from common.timeutil import operational_today
from queuing.main import app

import amsdp_test_support as support

client = TestClient(app)

ORG = "prio-org"
ORG_B = "prio-org-b"
BR = "prio-br"
BR_2 = "prio-br-2"
BR_B = "prio-br-b"
DOC = "prio-doc"
DOC_OTHER = "prio-doc-other"
PAT = "prio-pat-1"
PAT2 = "prio-pat-2"
PAT3 = "prio-pat-3"
APPT = "prio-appt-1"

RECEPT = "prio_reception"
ADMIN = "prio_admin"
DOCTOR = "prio_doctor"
ASSISTANT = "prio_assistant"
OTHER_ADMIN = "prio_other_admin"
BRANCH2_ADMIN = "prio_branch2_admin"

Q1, Q2, Q3 = "prio-q1", "prio-q2", "prio-q3"



def _purge():
    with SessionFactory() as s:
        orgs = [ORG, ORG_B]
        entries = [e.id for e in s.query(QueueEntry).filter(
            QueueEntry.organization_id.in_(orgs)).all()]
        if entries:
            s.query(AuditEvent).filter(
                AuditEvent.target_id.in_(entries)).delete(synchronize_session=False)
            s.query(QueueEntry).filter(
                QueueEntry.id.in_(entries)).delete(synchronize_session=False)
        s.query(AuditEvent).filter(
            AuditEvent.organization_id.in_(orgs)).delete(synchronize_session=False)
        s.query(Appointment).filter(
            Appointment.organization_id.in_(orgs)).delete(synchronize_session=False)
        s.query(Patient).filter(Patient.organization_id.in_(orgs)).delete(
            synchronize_session=False)
        s.query(StaffCapabilityGrant).filter(
            StaffCapabilityGrant.organization_id.in_(orgs)).delete(
                synchronize_session=False)
        # PO-RBAC-01: the assignment rows are this suite's business rows, and they
        # carry a foreign key to both the staff user and the doctor, so they have to
        # go before either.  Leaving one behind would also hand the next test a
        # doctor scope it never asked for.
        s.query(StaffDoctorAssignment).filter(
            StaffDoctorAssignment.organization_id.in_(orgs)).delete(
                synchronize_session=False)
        s.query(StaffUser).filter(StaffUser.organization_id.in_(orgs)).delete(
            synchronize_session=False)
        s.query(DoctorBranch).filter(DoctorBranch.branch_id.in_(
            [BR, BR_2, BR_B])).delete(synchronize_session=False)
        s.query(Doctor).filter(Doctor.organization_id.in_(orgs)).delete(
            synchronize_session=False)
        s.commit()


def _reset_priority_policy():
    """Return this module's organizations to the facility default policy.

    ``test_flag_only_records_the_flag_and_moves_nobody`` changes the *product*
    configuration to prove BR §28.6, and nothing used to put it back: the two
    tests that follow it then ran under ``flag_only``, so a priority call
    returned 200 while moving nobody and the staff list kept its old order —
    run 69's third failure, silently, because both are legitimate outcomes of
    that policy.  The organizations belong to this module, so the baseline is
    reset here rather than in the test that changes it, and the reset also heals
    a database a crashed earlier run left in the changed state.
    """
    with SessionFactory() as s:
        for org_id in (ORG, ORG_B):
            org = s.query(Organization).filter(Organization.id == org_id).first()
            if org is None:
                continue
            config = dict(org.config or {})
            block = dict(config.get("queue_config") or {})
            if "priority_policy" not in block:
                continue
            block.pop("priority_policy")
            if block:
                config["queue_config"] = block
            else:
                config.pop("queue_config", None)
            org.config = config
        s.commit()


def _seed():
    global TODAY
    _reset_priority_policy()
    support.ensure_org(ORG)
    support.ensure_org(ORG_B)
    support.ensure_branch(BR, ORG)
    support.ensure_branch(BR_2, ORG)
    support.ensure_branch(BR_B, ORG_B)
    support.ensure_doctor(DOC, ORG, name="Dr. Priority One")
    support.ensure_doctor(DOC_OTHER, ORG, name="Dr. Priority Two")
    for patient, name, mobile in ((PAT, "Priority Patient", "01800000401"),
                                  (PAT2, "Priority Patient Two", "01800000402"),
                                  (PAT3, "Priority Patient Three", "01800000403")):
        support.ensure_patient(patient, ORG, name=name, mobile=mobile)

    support.ensure_user(RECEPT, "receptionist", ORG, BR)
    support.ensure_user(ADMIN, "branch_admin", ORG, BR)
    support.ensure_user(DOCTOR, "doctor", ORG, BR)
    support.ensure_user(ASSISTANT, "assistant", ORG, BR)
    support.ensure_user(OTHER_ADMIN, "branch_admin", ORG_B, BR_B)
    support.ensure_user(BRANCH2_ADMIN, "branch_admin", ORG, BR_2)

    with SessionFactory() as s:
        # The doctor and the assistant are assigned to DOC, so a foreign entry is
        # invisible to them (RBAC-R3 / C2) — including through this new route.
        # PO-RBAC-01: ``staff_doctor_assignments`` is the authoritative scope and
        # is what ``get_current_user`` reads once the table exists; the legacy
        # column is kept in step the way migration f8a1b2c3d4e5 backfilled it, but
        # writing it alone grants nothing — run 69's ``404 == 200``, where the
        # fixture believed it had assigned a doctor and the request disagreed.
        for username in (DOCTOR, ASSISTANT):
            row = s.query(StaffUser).filter(StaffUser.username == username).first()
            row.doctor_id = DOC
            s.add(StaffDoctorAssignment(
                id=f"prio-assign-{username}", staff_user_id=row.id,
                doctor_id=DOC, organization_id=ORG, status="active"))
        day = operational_today(s, ORG)
        TODAY = day
        s.add(Appointment(id=APPT, organization_id=ORG, branch_id=BR,
                          patient_id=PAT, doctor_id=DOC, appointment_date=day,
                          start_time="10:00", serial_number=7,
                          status="CONFIRMED", status_history=[],
                          token_number="A-007"))
        for index, (entry_id, token, patient) in enumerate(
                ((Q1, "P-001", PAT), (Q2, "P-002", PAT2), (Q3, "P-003", PAT3)),
                start=1):
            s.add(QueueEntry(id=entry_id, organization_id=ORG, branch_id=BR,
                             doctor_id=DOC, date=day, position=index, token=token,
                             patient_id=patient,
                             appointment_id=(APPT if index == 1 else None),
                             entry_source="appointment", status="waiting",
                             status_history=[], position_history=[],
                             priority_level=0, priority_history=[]))
        s.commit()


@pytest.fixture(autouse=True)
def _fresh():
    _purge()
    _seed()
    yield
    _purge()


def _post(entry_id, user, *, action="assign", reason="chest pain", **extra):
    body = {"action": action, "reason": reason}
    body.update(extra)
    return client.post(f"/api/v1/queue/{entry_id}/priority", json=body,
                       headers=support.headers(user))


def _entry(entry_id):
    with SessionFactory() as s:
        return s.query(QueueEntry).filter(QueueEntry.id == entry_id).first()


def _audit(action):
    with SessionFactory() as s:
        return s.query(AuditEvent).filter(
            AuditEvent.organization_id.in_([ORG, ORG_B]),
            AuditEvent.action == action).all()



# ---------------------------------------------------------------------------
# Assignment
# ---------------------------------------------------------------------------

def test_a_receptionist_may_assign_priority_and_the_row_moves_to_the_front():
    response = _post(Q3, RECEPT, reason="chest pain, doctor notified")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["priority"] is True
    assert body["priority_level"] == 1
    assert body["position"] == 1
    assert body["priority_reason"] == "chest pain, doctor notified"
    assert body["priority_policy"] == "front_of_queue"

    positions = {row_id: _entry(row_id).position for row_id in (Q1, Q2, Q3)}
    assert positions == {Q1: 2, Q2: 3, Q3: 1}
    # The rows it passed keep their relative order.
    assert positions[Q1] < positions[Q2]


def test_the_assignment_writes_one_audit_row_with_before_and_after():
    assert _post(Q3, ADMIN, reason="urgent review").status_code == 200
    rows = _audit("queue.priority.assign")
    assert len(rows) == 1
    row = rows[0]
    assert row.target_id == Q3
    assert row.actor_role == "branch_admin"
    assert row.reason == "urgent review"
    assert row.before == {"priority_level": 0, "priority_reason": "",
                          "position": 3}
    assert row.after["priority_level"] == 1
    assert row.after["position"] == 1
    assert row.after["policy"] == "front_of_queue"
    assert row.after["moved_rows"] == 3


def test_every_row_that_moved_keeps_a_position_history_entry():
    assert _post(Q3, RECEPT).status_code == 200
    repositioned = _audit("queue.reposition")
    assert len(repositioned) == 3
    for row in repositioned:
        assert row.before["position"] != row.after["position"]
        entry = _entry(row.target_id)
        history = entry.position_history or []
        assert history and history[-1]["to"] == entry.position
    # The prioritised row's own history says why it moved.
    moved = _entry(Q3).position_history[-1]
    assert moved["from"] == 3 and moved["to"] == 1
    assert "priority" in moved["reason"]


def test_the_entry_keeps_an_append_only_priority_history():
    assert _post(Q3, RECEPT, reason="first reason").status_code == 200
    entry = _entry(Q3)
    assert len(entry.priority_history) == 1
    record = entry.priority_history[0]
    assert record["action"] == "assign"
    assert record["level"] == 1
    assert record["reason"] == "first reason"
    assert record["previous_position"] == 3
    assert record["position"] == 1
    assert record["actor"]


def test_a_second_priority_goes_behind_the_first():
    """Emergencies do not leapfrog each other."""
    assert _post(Q3, RECEPT).status_code == 200
    assert _post(Q2, RECEPT, reason="second emergency").status_code == 200
    positions = {row_id: _entry(row_id).position for row_id in (Q1, Q2, Q3)}
    assert positions[Q3] == 1 and positions[Q2] == 2 and positions[Q1] == 3


def test_assigning_priority_to_the_row_already_first_moves_nobody():
    assert _post(Q1, RECEPT).status_code == 200
    assert _audit("queue.reposition") == []
    assert _entry(Q1).position == 1


# ---------------------------------------------------------------------------
# Removal
# ---------------------------------------------------------------------------

def test_removing_priority_clears_the_flag_and_does_not_move_the_patient():
    assert _post(Q3, RECEPT).status_code == 200
    response = _post(Q3, RECEPT, action="remove", reason="doctor reviewed")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["priority"] is False
    assert body["priority_level"] == 0
    # BR §27.4/§27.6: the flag is not a position.  Removal does not reorder.
    assert body["position"] == 1
    assert _entry(Q3).priority_reason == ""

    rows = _audit("queue.priority.remove")
    assert len(rows) == 1
    assert rows[0].before["priority_level"] == 1
    assert rows[0].after["priority_level"] == 0
    # Both halves of the story stay on the entry.
    actions = [record["action"] for record in _entry(Q3).priority_history]
    assert actions == ["assign", "remove"]


def test_a_repeat_assignment_is_refused():
    assert _post(Q3, RECEPT).status_code == 200
    response = _post(Q3, RECEPT)
    assert response.status_code == 422
    assert "already prioritised" in response.text
    assert len(_entry(Q3).priority_history) == 1


def test_removing_priority_that_was_never_assigned_is_refused():
    response = _post(Q2, RECEPT, action="remove")
    assert response.status_code == 422
    assert "not prioritised" in response.text
    assert _entry(Q2).position == 2



# ---------------------------------------------------------------------------
# Authorisation and isolation
# ---------------------------------------------------------------------------

def test_a_doctor_is_refused_and_the_refusal_is_recorded_once():
    response = _post(Q1, DOCTOR)
    assert response.status_code == 403
    denials = _audit("queue.priority.denied")
    assert len(denials) == 1
    denial = denials[0]
    assert denial.after["status"] == 403
    assert denial.after["capability"] == "queue.reorder"
    assert denial.actor_role == "doctor"
    # One denial, one row: the generic recorder must not write a second.
    assert _audit("request.denied") == []
    assert _entry(Q1).priority_level == 0


def test_an_assistant_is_refused():
    assert _post(Q1, ASSISTANT).status_code == 403
    assert _entry(Q1).priority_level == 0


def test_a_foreign_tenant_entry_is_a_non_disclosing_404():
    response = _post(Q1, OTHER_ADMIN)
    assert response.status_code == 404
    assert response.json()["detail"] == "queue entry not found"
    denials = _audit("queue.priority.denied")
    assert [row.organization_id for row in denials] == [ORG_B]
    assert _entry(Q1).priority_level == 0


def test_an_entry_in_another_branch_of_the_same_tenant_is_404():
    response = _post(Q1, BRANCH2_ADMIN)
    assert response.status_code == 404
    assert _entry(Q1).priority_level == 0


def test_a_granted_doctor_may_prioritise_their_own_patient_only():
    """A staff-level grant widens the capability, never the doctor scope.

    The doctor's scope comes from the assignment ``_seed`` writes, not from the
    grant: without it this same request is a 404 (see the test below).
    """
    support.ensure_user(DOCTOR, "doctor", ORG, BR)
    with SessionFactory() as s:
        doctor = s.query(StaffUser).filter(StaffUser.username == DOCTOR).first()
        s.add(StaffCapabilityGrant(id="prio-grant-1", organization_id=ORG,
                                   staff_user_id=doctor.id,
                                   capability="queue.reorder", status="active",
                                   granted_by=ADMIN))
        s.commit()
    assert _post(Q2, DOCTOR, reason="own patient, urgent").status_code == 200

    # Another doctor's entry is still invisible to them.
    with SessionFactory() as s:
        day = operational_today(s, ORG)
        s.add(QueueEntry(id="prio-foreign", organization_id=ORG, branch_id=BR,
                         doctor_id=DOC_OTHER, date=day, position=1,
                         token="X-001", patient_id=PAT, entry_source="walk_in",
                         status="waiting", status_history=[], position_history=[],
                         priority_level=0, priority_history=[]))
        s.commit()
    assert _post("prio-foreign", DOCTOR).status_code == 404


def test_a_granted_doctor_without_an_assignment_still_sees_nothing():
    """PO-RBAC-01: the capability alone never widens the doctor's scope.

    The mirror of the test above, and the regression guard for run 69's
    ``404 == 200``: same grant, same request, but the assignment is revoked.  A
    revoked row stays on the table for the audit trail and is excluded by
    ``status``, so this also proves revocation is read live rather than cached.
    """
    support.ensure_user(DOCTOR, "doctor", ORG, BR)
    with SessionFactory() as s:
        doctor = s.query(StaffUser).filter(StaffUser.username == DOCTOR).first()
        s.add(StaffCapabilityGrant(id="prio-grant-2", organization_id=ORG,
                                   staff_user_id=doctor.id,
                                   capability="queue.reorder", status="active",
                                   granted_by=ADMIN))
        for row in s.query(StaffDoctorAssignment).filter(
                StaffDoctorAssignment.staff_user_id == doctor.id).all():
            row.status = "revoked"
        s.commit()
    assert _post(Q2, DOCTOR).status_code == 404
    assert _entry(Q2).priority_level == 0
    assert [row.target_id for row in _audit("queue.priority.denied")] == [Q2]


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("reason", ["", "   ", "ab", "x" * 201,
                                    "emergency\nrequest"])
def test_an_invalid_reason_changes_nothing(reason):
    response = _post(Q2, RECEPT, reason=reason)
    assert response.status_code == 422
    entry = _entry(Q2)
    assert entry.priority_level == 0
    assert entry.position == 2
    assert entry.priority_history == []
    assert _audit("queue.priority.assign") == []


def test_an_unknown_action_is_refused():
    response = _post(Q2, RECEPT, action="level_2")
    assert response.status_code == 422
    assert "unknown action" in response.text
    assert _entry(Q2).priority_level == 0


def test_a_finished_entry_cannot_have_its_priority_changed():
    with SessionFactory() as s:
        row = s.query(QueueEntry).filter(QueueEntry.id == Q2).first()
        row.status = "completed"
        s.commit()
    response = _post(Q2, RECEPT)
    assert response.status_code == 422
    assert "completed" in response.text



# ---------------------------------------------------------------------------
# Policy, capacity and consistency
# ---------------------------------------------------------------------------

def test_flag_only_records_the_flag_and_moves_nobody():
    """BR §28.6: the facility decides whether priority reorders the queue."""
    with SessionFactory() as s:
        org = s.query(Organization).filter(Organization.id == ORG).first()
        config = dict(org.config or {})
        block = dict(config.get("queue_config") or {})
        block["priority_policy"] = "flag_only"
        config["queue_config"] = block
        org.config = config
        s.commit()
    response = _post(Q3, RECEPT)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["priority"] is True
    assert body["priority_policy"] == "flag_only"
    assert body["moved_rows"] == 0
    assert _entry(Q3).position == 3
    assert _audit("queue.reposition") == []


def test_priority_does_not_touch_the_appointment_or_its_token():
    with SessionFactory() as s:
        before = s.query(Appointment).filter(Appointment.id == APPT).first()
        snapshot = (before.status, before.appointment_date, before.start_time,
                    before.token_number, before.serial_number)
    assert _post(Q1, RECEPT).status_code == 200
    with SessionFactory() as s:
        after = s.query(Appointment).filter(Appointment.id == APPT).first()
        assert (after.status, after.appointment_date, after.start_time,
                after.token_number, after.serial_number) == snapshot
    assert _entry(Q1).token == "P-001"


def test_a_priority_change_allocates_no_new_token():
    response = _post(Q2, RECEPT)
    assert response.status_code == 200
    assert response.json()["token"] == "P-002"
    with SessionFactory() as s:
        tokens = [row.token for row in s.query(QueueEntry).filter(
            QueueEntry.organization_id == ORG).all()]
    assert sorted(tokens) == ["P-001", "P-002", "P-003"]


def test_two_concurrent_assignments_leave_a_unique_ordered_queue():
    """The day queue is locked in one ordered statement, so two moves cannot collide.

    Both requests must answer 200.  The list records each thread's outcome — and
    a thread that raises records its traceback instead of vanishing — because a
    missing result is not evidence of anything: run 69 reported ``[200]`` and
    nothing else, which said a request had died but not why.  ``TestClient`` here
    keeps server exceptions as 500 responses, so a failed request shows up as a
    status rather than escaping the thread.
    """
    results = []

    def assign(entry_id):
        local = TestClient(app, raise_server_exceptions=False)
        try:
            response = local.post(
                f"/api/v1/queue/{entry_id}/priority",
                json={"action": "assign", "reason": "concurrent emergency"},
                headers=support.headers(RECEPT))
        except Exception:                # pragma: no cover - diagnostic only
            results.append((f"raised on {entry_id}",
                            traceback.format_exc(limit=2)[-400:]))
            return
        results.append((response.status_code, response.text[:200]))

    threads = [threading.Thread(target=assign, args=(Q2,)),
               threading.Thread(target=assign, args=(Q3,))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    statuses = [status for status, _ in results]
    assert statuses.count(200) == 2, results
    with SessionFactory() as s:
        rows = s.query(QueueEntry).filter(
            QueueEntry.organization_id == ORG,
            QueueEntry.doctor_id == DOC).all()
        # (id, position, priority_level) as stored, so a failure says what the
        # queue actually looked like instead of only that it was not what the
        # contract promises.
        observed = sorted((row.id, row.position, row.priority_level or 0)
                          for row in rows)
    assert len(observed) == 3, (observed, results)
    flagged = [entry_id for entry_id, _, level in observed if level > 0]
    assert set(flagged) == {Q2, Q3}, (observed, results)
    positions = [position for _, position, _ in observed]
    assert sorted(positions) == [1, 2, 3], (observed, results)
    assert len(_audit("queue.priority.assign")) == 2


def test_a_second_decision_on_the_same_queue_waits_for_the_first():
    """The queue-day is locked for the *decision*, not only for its rows.

    Run 71 is why this test exists.  Two threads were enough to prove the old
    row-lock ordering could still let two decisions read the queue before either
    wrote it (two entries left sharing position 1), and a green run would not
    have said whether that had gone away.  This checks the guarantee directly:
    one transaction holds the decision lock, a second one asks for it, and the
    second's call does not return until the first lets go.
    """
    from queuing.priority import _serialise_queue_decisions

    took_lock = threading.Event()
    ready = threading.Event()
    let_go = threading.Event()
    events = {}

    def hold():
        with SessionFactory() as s:
            row = s.query(QueueEntry).filter(QueueEntry.id == Q2).first()
            _serialise_queue_decisions(s, row)
            took_lock.set()
            let_go.wait(timeout=15)
            s.rollback()

    def ask_second():
        with SessionFactory() as s:
            row = s.query(QueueEntry).filter(QueueEntry.id == Q3).first()
            ready.set()
            events["entered"] = time.monotonic()
            _serialise_queue_decisions(s, row)      # same doctor and day: waits
            events["returned"] = time.monotonic()
            s.rollback()

    holder = threading.Thread(target=hold)
    holder.start()
    try:
        assert took_lock.wait(timeout=15), "the first transaction never locked"
        second = threading.Thread(target=ask_second)
        second.start()
        assert ready.wait(timeout=15), "the second decision never started"
        time.sleep(0.5)                    # it is inside the wait by now
        blocked = "returned" not in events
        events["released"] = time.monotonic()
        let_go.set()
        second.join(timeout=15)
        holder.join(timeout=15)
    finally:
        let_go.set()
    assert blocked, events
    # It could not have returned before the holder let go.
    assert events["returned"] >= events["released"], events


def test_the_staff_list_reflects_the_new_order():
    assert _post(Q3, RECEPT).status_code == 200
    day = TODAY.strftime("%Y-%m-%d")
    response = client.get(
        f"/api/v1/queue?doctor_id={DOC}&date={day}&branch_id={BR}",
        headers=support.headers(RECEPT))
    assert response.status_code == 200, response.text
    tokens = [row["token"] for row in response.json()["entries"]]
    assert tokens == ["P-003", "P-001", "P-002"]
    assert response.json()["entries"][0]["priority"] is True


def test_the_public_board_keeps_reading_the_same_queue():
    """The board aggregates by ``position``; a priority flag is not a status.

    A prioritised *waiting* patient therefore never becomes the token on the
    board — only ``called``/``in_consultation`` rows are served — and the board's
    waiting count is unchanged by the flag.
    """
    assert _post(Q3, RECEPT).status_code == 200
    response = client.get(f"/api/v1/queue/display/{ORG.upper()}/{BR.upper()}")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["doctors"] and body["doctors"][0]["patients_waiting"] == 3
    assert body["doctors"][0]["currently_serving"] in (None, "")
    # No priority field is published on the public board.
    assert "priority" not in response.text

TODAY = None          # resolved per test, from the organisation's clock
