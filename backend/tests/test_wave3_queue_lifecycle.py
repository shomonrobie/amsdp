"""W3.1 - the queue check-in and status lifecycle, tested where it can be.

What this module proves
-----------------------
1. **One allocator for both entry points.** A scheduled check-in
   (``POST /api/v1/queue/check-in``) and a walk-in registration
   (``POST /api/v1/queue/enqueue``) both take their token from
   ``common.queue_tokens.allocate_daily_token`` through the same two helpers. The
   module contains exactly one formatter and one counter call.
2. **Allocation is atomic in shape.** The allocator's statement is
   ``INSERT ... ON CONFLICT ... RETURNING`` -- no ``COUNT(*) + 1`` anywhere -- and a
   rolled-back enqueue does not burn a serial (tested on a scratch database).
3. **Transitions are a closed table.** Every status the queue can reach, every
   action it accepts, and the four terminal statuses are assertions here rather
   than a reading of ``_TRANSITIONS``.
4. **The board and the patient page agree.** They publish the same live-status
   set (``common.queue_view``) and choose "currently serving" by one rule.
5. **Display scopes are tenant-bound.** The board's query is constrained to the
   organization that owns the branch *and* to a doctor in that organization.

What it does **not** prove
--------------------------
* **Concurrency.** Two connections racing one counter needs PostgreSQL, which is
  **BLOCKED** on this host. SQLite serialises writers, so a race here would prove
  nothing about production.
* **Duplicate check-in over HTTP** and the branch/doctor scope 404s: both need the
  database. The guard exists in ``check_in_appointment`` (one active entry per
  appointment) and is asserted at source, not executed.
"""

from datetime import date

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

import common.models                                             # noqa: F401
from common.database import Base
from common.queue_tokens import allocate_daily_token
from common.queue_view import (ACTIVE_QUEUE_STATUSES, SERVING_PRIORITY,
                               WAITING_QUEUE_STATUSES, serving_entry,
                               serving_token)

from appointment import tracking as tracking_module
from queuing import display as display_module
from queuing import main as queuing_main

DAY = date(2026, 11, 28)
DOCTOR = "scn-dr-111"


def _create_sqlite_schema(engine):
    restored = []
    for table in Base.metadata.tables.values():
        for index in table.indexes:
            options = getattr(index, "dialect_kwargs", {}) or {}
            if index.unique and any(key.startswith("postgresql") for key in options):
                restored.append((index, index.unique))
                index.unique = False
    try:
        Base.metadata.create_all(engine)
    finally:
        for index, unique in restored:
            index.unique = unique


@pytest.fixture()
def session():
    engine = create_engine("sqlite://")
    _create_sqlite_schema(engine)
    s = Session(engine)
    try:
        yield s
    finally:
        s.rollback()
        s.close()


def _row(position, status, token=None, appointment_id=None):
    from types import SimpleNamespace
    return SimpleNamespace(position=position, status=status,
                           token=token or f"T-SCN-DR-{position:03d}",
                           appointment_id=appointment_id or f"ap-{position}")


# ---------------------------------------------------------------------------
# 1. One allocator, two entry points
# ---------------------------------------------------------------------------

def test_both_entry_points_allocate_through_the_one_authority():
    main_source = open(queuing_main.__file__, encoding="utf-8").read()
    # One counter call, one formatter, and every entry point goes through them.
    assert main_source.count("allocate_daily_token(") == 1
    assert main_source.count("return token_for(") == 1
    assert main_source.count("_token_for(") == 3          # def + two call sites
    assert main_source.count("_next_sequence(session") == 3
    for entry_point in ("def check_in_appointment", "def enqueue_patient"):
        body = main_source.split(entry_point, 1)[1]
        assert "_next_sequence(session" in body, entry_point
        assert "_token_for(" in body, entry_point


def test_no_entry_point_counts_rows_to_build_a_token():
    """The defect SEQ4-TOKEN-P1 was exactly this: ``count(*) + 1`` as a token."""
    main_source = open(queuing_main.__file__, encoding="utf-8").read()
    for forbidden in ("count(*) + 1", "COUNT(*) + 1", "len(entries) + 1"):
        assert forbidden not in main_source


def test_the_counter_statement_is_the_atomic_one():
    from common import queue_tokens
    source = open(queue_tokens.__file__, encoding="utf-8").read()
    assert "INSERT INTO queue_sequences (doctor_id, date, last_value)" in source
    assert "ON CONFLICT (doctor_id, date)" in source
    assert "DO UPDATE SET last_value = queue_sequences.last_value + 1" in source
    assert "RETURNING last_value" in source


def test_a_rolled_back_enqueue_does_not_burn_a_serial(session):
    """The counter row belongs to the caller's transaction, by design."""
    first, first_token = allocate_daily_token(session, DOCTOR, DAY)
    session.rollback()
    again, again_token = allocate_daily_token(session, DOCTOR, DAY)
    assert (first, first_token) == (again, again_token) == (1, "T-SCN-DR-001")


def test_serials_advance_one_at_a_time(session):
    issued = [allocate_daily_token(session, DOCTOR, DAY) for _ in range(3)]
    assert [serial for serial, _ in issued] == [1, 2, 3]
    assert [token for _, token in issued] == ["T-SCN-DR-001", "T-SCN-DR-002",
                                              "T-SCN-DR-003"]
    # A different doctor has their own counter: per-(doctor, day), never global.
    other, other_token = allocate_daily_token(session, "scn-dr-112", DAY)
    assert (other, other_token) == (1, "T-SCN-DR-001")


# ---------------------------------------------------------------------------
# 2. The transition table is closed
# ---------------------------------------------------------------------------

def test_every_queue_status_is_in_the_transition_table():
    from queuing.main import _TRANSITIONS
    assert set(_TRANSITIONS) == {"waiting", "called", "in_consultation",
                                 "skipped", "completed", "cancelled", "no_show"}


def test_the_terminal_statuses_accept_nothing():
    from queuing.main import _TRANSITIONS
    for terminal in ("completed", "cancelled", "no_show"):
        assert _TRANSITIONS[terminal] == (), terminal


def test_a_patient_cannot_be_called_twice():
    """MP-08: `call` from `called` is refused, so a retry cannot announce twice."""
    from queuing.main import _TRANSITIONS
    assert "call" in _TRANSITIONS["waiting"]
    assert "call" not in _TRANSITIONS["called"]
    assert "recall" in _TRANSITIONS["called"]


def test_cancellation_is_available_until_the_patient_is_seen():
    from queuing.main import _TRANSITIONS
    for status in ("waiting", "called", "skipped"):
        assert "cancel" in _TRANSITIONS[status], status
    assert "cancel" not in _TRANSITIONS["in_consultation"]


def test_every_action_maps_to_exactly_one_status():
    from queuing.main import _NEXT_STATUS, _TRANSITIONS
    used = {action for actions in _TRANSITIONS.values() for action in actions}
    assert used <= set(_NEXT_STATUS), sorted(used - set(_NEXT_STATUS))
    # Nothing maps to a status the table does not itself know about.
    assert set(_NEXT_STATUS.values()) <= set(_TRANSITIONS)


def test_a_skipped_turn_can_be_recovered():
    from queuing.main import _TRANSITIONS
    assert "call" in _TRANSITIONS["skipped"]      # BR §27A.3 recovery, end of queue
    assert "reinsert" in _TRANSITIONS["skipped"]


def test_a_duplicate_check_in_is_refused_by_the_route():
    """One live entry per appointment, checked before anything is written."""
    source = open(queuing_main.__file__, encoding="utf-8").read()
    body = source.split("def check_in_appointment", 1)[1].split("def enqueue_patient")[0]
    assert 'QueueEntry.appointment_id == appt.id' in body
    assert "appointment is already queued" in body


# ---------------------------------------------------------------------------
# 3. The board and the patient page agree
# ---------------------------------------------------------------------------

def test_the_board_and_the_page_share_the_live_status_set():
    assert display_module._ACTIVE is tracking_module.PUBLIC_QUEUE_STATUSES
    assert tracking_module.PUBLIC_QUEUE_STATUSES == ACTIVE_QUEUE_STATUSES
    assert display_module._WAITING == WAITING_QUEUE_STATUSES
    assert set(WAITING_QUEUE_STATUSES) <= set(ACTIVE_QUEUE_STATUSES)


def test_the_serving_rule_prefers_the_consultation():
    assert SERVING_PRIORITY == ("in_consultation", "called")
    assert serving_entry([_row(1, "called"), _row(2, "in_consultation")]).token \
        == "T-SCN-DR-002"
    assert serving_entry([_row(1, "waiting"), _row(2, "called")]).token \
        == "T-SCN-DR-002"
    assert serving_entry([_row(1, "waiting")]).token == "T-SCN-DR-001"
    assert serving_entry([]) is None
    assert serving_token([]) is None


def test_the_board_publishes_the_consultation_before_the_called_patient():
    """The board's own aggregation must use the same order as the page."""
    source = open(display_module.__file__, encoding="utf-8").read()
    assert '"currently_serving": b["in_consultation"] or b["called"]' in source


def test_the_board_reads_the_entry_token_unchanged():
    source = open(display_module.__file__, encoding="utf-8").read()
    assert 'b["in_consultation"] = qe.token' in source
    assert 'b["called"] = qe.token' in source


# ---------------------------------------------------------------------------
# 4. Tenant and branch scoping on the public board
# ---------------------------------------------------------------------------

def test_the_board_query_is_tenant_and_branch_constrained():
    source = open(display_module.__file__, encoding="utf-8").read()
    assert "QueueEntry.organization_id == org.id" in source
    assert "QueueEntry.branch_id == branch.id" in source
    assert "Doctor.organization_id == org.id" in source
    # The organization comes from the path and is resolved to a branch first.
    assert "_org_branch_or_404" in source


def test_the_board_publishes_no_patient_field():
    """`doctor_name`, a waiting count and a token - nothing that names a patient."""
    from common.pii import identity_leaks
    # The payload shape the board builds, with a realistic value in each field.
    sample = {"doctor_name": "Dr A", "currently_serving": "T-SCN-DR-004",
              "patients_waiting": 3}
    assert identity_leaks(sample) == []
    # ...and the board's source never mentions a patient name at all.
    source = open(display_module.__file__, encoding="utf-8").read()
    for forbidden in ("patient_name", "patient.mobile", "Patient.mobile"):
        assert forbidden not in source


def test_the_room_snapshot_is_branch_scoped_on_the_staff_queue():
    """QUE-006 / F4: the room a slip prints is the booking snapshot, org-scoped."""
    source = open(queuing_main.__file__, encoding="utf-8").read()
    assert "Appointment.organization_id.in_({e.organization_id for e in entries})" \
        in source
