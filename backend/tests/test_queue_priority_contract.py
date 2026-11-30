"""MP-09 / BR §28 — priority management: the rules that need no database.

What is proved here (and what is *not*)
---------------------------------------
These are **contract** tests: they exercise the decisions priority makes —
action parsing, bounded reasons, where a prioritised entry belongs, what a move
does to a gapped queue, which capability answers the question, which policy is in
force, what the queue payload carries — by calling the module directly, without a
session and without a server process.

They deliberately do **not** claim the write path works: the route's persistence,
authorisation, audit rows and concurrent behaviour are exercised by
``test_queue_priority.py``, which needs PostgreSQL (environment item **B-5**).
A green run here means *the rules are right*, not *the feature is verified* — the
implementation report says the same thing in the same words.
"""

import ast
import os
import sys
from datetime import date, datetime, timezone
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from common.config import (DEFAULT_PRIORITY_POLICY, PRIORITY_POLICIES,
                           get_priority_policy, get_queue_config)
from common.models import QueueEntry
from common.permissions import DELEGABLE_CAPABILITIES, PERMISSIONS, check_granted
from queuing import priority as priority_module
from queuing.priority import (MAX_REASON_LENGTH, MIN_REASON_LENGTH,
                              PRIORITY_CAPABILITY, needs_move, normalise_reason,
                              parse_action, plan_move, priority_fields,
                              priority_insert_index)

BACKEND = os.path.join(os.path.dirname(__file__), "..")
MIGRATION = os.path.join(BACKEND, "alembic", "versions",
                         "f2c8d1a4b907_add_queue_entry_priority.py")


# ---------------------------------------------------------------------------
# Action parsing
# ---------------------------------------------------------------------------

def test_the_default_action_is_assign():
    assert parse_action(None) == "assign"
    assert parse_action("") == "assign"
    assert parse_action("   ") == "assign"


def test_actions_are_case_and_whitespace_insensitive():
    assert parse_action(" ASSIGN ") == "assign"
    assert parse_action("Remove") == "remove"


def test_an_unknown_action_is_refused_by_name():
    with pytest.raises(ValueError) as excinfo:
        parse_action("promote")
    message = str(excinfo.value)
    assert "unknown action" in message
    assert "assign" in message and "remove" in message


def test_there_is_no_third_action():
    """A severity scale would be clinical triage (BR §28.5).  There is none."""
    assert priority_module.PRIORITY_ACTIONS == ("assign", "remove")
    with pytest.raises(ValueError):
        parse_action("level_2")


# ---------------------------------------------------------------------------
# The bounded reason
# ---------------------------------------------------------------------------

def test_a_reason_is_required():
    with pytest.raises(ValueError) as excinfo:
        normalise_reason(None)
    assert "reason is required" in str(excinfo.value)


def test_a_blank_reason_is_required():
    for value in ("", "   ", "\t"):
        with pytest.raises(ValueError):
            normalise_reason(value)


def test_a_reason_shorter_than_the_minimum_is_refused():
    with pytest.raises(ValueError) as excinfo:
        normalise_reason("a" * (MIN_REASON_LENGTH - 1))
    assert "at least" in str(excinfo.value)


def test_a_reason_longer_than_the_maximum_is_refused():
    with pytest.raises(ValueError) as excinfo:
        normalise_reason("a" * (MAX_REASON_LENGTH + 1))
    assert "at most" in str(excinfo.value)


def test_a_reason_of_exactly_the_maximum_is_accepted():
    value = "a" * MAX_REASON_LENGTH
    assert normalise_reason(value) == value


def test_multiline_reasons_are_refused():
    """A newline in a reason would forge the shape of an audit log line."""
    for value in ("emergency\nrequest", "emergency\rrequest", "a\tb"):
        with pytest.raises(ValueError) as excinfo:
            normalise_reason(value)
        assert "single line" in str(excinfo.value)


def test_a_reason_is_trimmed_but_otherwise_preserved():
    assert normalise_reason("  chest pain, doctor asked  ") == "chest pain, doctor asked"
    # Non-ASCII reasons are data, not an error: the queue is bilingual.
    assert normalise_reason("  বুকে ব্যথা  ") == "বুকে ব্যথা"



# ---------------------------------------------------------------------------
# Where a prioritised entry belongs
# ---------------------------------------------------------------------------

def test_the_first_priority_goes_to_the_front():
    assert priority_insert_index([0, 0, 0]) == 0


def test_an_empty_queue_has_one_place():
    assert priority_insert_index([]) == 0


def test_a_prioritised_block_does_not_let_a_newcomer_leapfrog():
    """Two emergencies keep the order they were recognised in."""
    assert priority_insert_index([1, 1, 0, 0]) == 2
    assert priority_insert_index([1, 0, 0]) == 1


def test_an_already_prioritised_queue_places_the_newcomer_last():
    assert priority_insert_index([1, 1, 1]) == 3


def test_flag_only_never_moves_anybody():
    assert priority_insert_index([0, 0, 0], "flag_only") is None
    assert priority_insert_index([1, 0], "flag_only") is None


def test_an_unknown_policy_moves_nobody():
    """Only ``front_of_queue`` moves rows; anything else is treated as ``flag_only``."""
    assert priority_insert_index([0, 0], "move_everything") is None


def test_malformed_levels_are_treated_as_not_prioritised():
    assert priority_insert_index([None, "x", 1]) == 0


def test_no_move_when_the_entry_is_already_ahead():
    assert needs_move(0, 0) is False
    assert needs_move(0, 2) is False
    assert needs_move(1, None) is False
    assert needs_move(3, 1) is True


def test_plan_move_shifts_the_rows_above_it():
    assert plan_move([1, 2, 3], 2, 0) == [(0, 1, 2), (1, 2, 3), (2, 3, 1)]


def test_plan_move_keeps_a_gapped_queue_gapped_and_unique():
    """A cancellation leaves holes; a move must not renumber the whole queue."""
    changes = plan_move([1, 4, 9], 2, 1)
    assert changes == [(1, 4, 5), (2, 9, 4)]
    new_positions = [new for _, _, new in changes]
    assert len(set(new_positions)) == len(new_positions)


def test_plan_move_puts_the_prioritised_row_second_and_keeps_the_rest_in_order():
    positions = [2, 3, 5, 8]
    final = list(positions)
    for index, _, new in plan_move(positions, 3, 1):
        final[index] = new
    # The prioritised row takes the position the second row held (3); the two
    # rows it passed move down one place each; the untouched row keeps 2.
    assert final == [2, 4, 6, 3]
    # Reading back in position order: 2, then the prioritised row (3), then 4, 6.
    order = sorted(range(len(final)), key=lambda i: final[i])
    assert order == [0, 3, 1, 2]


def test_plan_move_is_empty_when_no_move_is_needed():
    assert plan_move([1, 2, 3], 0, 0) == []


# ---------------------------------------------------------------------------
# The payload the queue list, the display and the staff UI read
# ---------------------------------------------------------------------------

def test_priority_fields_are_additive_and_none_safe():
    fields = priority_fields(SimpleNamespace())
    assert fields == {"priority": False, "priority_level": 0,
                      "priority_reason": "", "priority_set_at": "",
                      "priority_set_by": "", "priority_history": []}


def test_priority_fields_describe_a_flagged_entry():
    flagged = SimpleNamespace(priority_level=1, priority_reason="chest pain",
                              priority_set_at=datetime(2026, 11, 28,
                                                       tzinfo=timezone.utc),
                              priority_set_by="staff-1",
                              priority_history=[{"action": "assign"}])
    fields = priority_fields(flagged)
    assert fields["priority"] is True
    assert fields["priority_level"] == 1
    assert fields["priority_reason"] == "chest pain"
    assert fields["priority_set_by"] == "staff-1"
    assert fields["priority_set_at"].startswith("2026-11-28")


def test_priority_fields_returns_a_copy_of_the_history():
    entry = SimpleNamespace(priority_level=0,
                            priority_history=[{"action": "assign"}])
    priority_fields(entry)["priority_history"].append({"action": "forged"})
    assert len(entry.priority_history) == 1


def test_the_queue_list_payload_carries_the_priority_fields():
    """The list, the row dict and the priority route share one serializer."""
    from queuing.main import _entry_to_dict
    entry = SimpleNamespace(
        id="q-1", organization_id="org", branch_id="br", doctor_id="doc",
        date=date(2026, 11, 28), position=3, token="D-003",
        patient_id="pat", appointment_id=None, entry_source="walk_in",
        status="waiting", status_history=[], position_history=[],
        priority_level=1, priority_reason="chest pain", priority_set_by="staff-1",
        priority_set_at=datetime(2026, 11, 28, tzinfo=timezone.utc),
        priority_history=[{"action": "assign"}], notes="", added_by="",
        created_at=None)
    payload = _entry_to_dict(entry)
    assert payload["priority"] is True
    assert payload["priority_level"] == 1
    assert payload["priority_reason"] == "chest pain"
    # The ordering field is untouched by the flag.
    assert payload["position"] == 3



# ---------------------------------------------------------------------------
# Authorisation — an existing capability, not a new one
# ---------------------------------------------------------------------------

def test_priority_is_governed_by_the_existing_reorder_capability():
    assert PRIORITY_CAPABILITY == "queue.reorder"


def test_the_role_matrix_answers_the_priority_question():
    """The capability is the matrix's, so the answer needs no new vocabulary."""
    assert check_granted(PRIORITY_CAPABILITY, "receptionist") is True
    assert check_granted(PRIORITY_CAPABILITY, "branch_admin") is True
    assert check_granted(PRIORITY_CAPABILITY, "org_admin") is True
    assert check_granted(PRIORITY_CAPABILITY, "doctor") is False
    assert check_granted(PRIORITY_CAPABILITY, "assistant") is False
    assert check_granted(PRIORITY_CAPABILITY, "unknown_role") is False


def test_a_staff_grant_widens_the_capability_the_same_way_every_route_does():
    assert check_granted(PRIORITY_CAPABILITY, "doctor",
                         ["queue.reorder"]) is True


def test_no_priority_capability_was_invented():
    """A new capability is an owner decision, not a side effect of a feature."""
    for role, capabilities in PERMISSIONS.items():
        assert not any("priority" in c for c in capabilities), role
    assert not any("priority" in c for c in DELEGABLE_CAPABILITIES)


# ---------------------------------------------------------------------------
# The facility policy (BR §28.6)
# ---------------------------------------------------------------------------

def test_the_default_policy_is_an_approved_policy():
    assert DEFAULT_PRIORITY_POLICY in PRIORITY_POLICIES
    assert PRIORITY_POLICIES == ("front_of_queue", "flag_only")


@pytest.mark.parametrize("config", [None, {}, {"queue_config": None},
                                    {"queue_config": {}},
                                    {"queue_config": {"priority_policy": "wild"}},
                                    {"queue_config": {"priority_policy": 7}}])
def test_a_missing_or_malformed_policy_falls_back_to_the_default(config):
    assert get_priority_policy(config) == DEFAULT_PRIORITY_POLICY


def test_a_stored_policy_is_honoured():
    assert get_priority_policy(
        {"queue_config": {"priority_policy": "flag_only"}}) == "flag_only"


def test_the_queue_view_publishes_the_policy_it_will_apply():
    assert get_queue_config({})["priority_policy"] == DEFAULT_PRIORITY_POLICY
    assert get_queue_config(
        {"queue_config": {"priority_policy": "flag_only"}})["priority_policy"] == \
        "flag_only"

    assert plan_move([1, 2, 3], 1, None) == []


# ---------------------------------------------------------------------------
# One route, and no second ordering authority
# ---------------------------------------------------------------------------

def test_there_is_exactly_one_priority_route():
    routes = [(route.path, sorted(route.methods))
              for route in priority_module.router.routes]
    assert routes == [("/api/v1/queue/{entry_id}/priority", ["POST"])]


def test_the_priority_module_orders_by_position_and_nothing_else():
    """A second ordering authority could disagree with the desk and the board."""
    with open(priority_module.__file__, encoding="utf-8") as handle:
        source = handle.read()
    assert "QueueEntry.position, QueueEntry.created_at" in source
    assert "priority_level.desc" not in source
    assert "order_by(QueueEntry.priority" not in source


def test_the_queue_list_still_orders_by_position_only():
    with open(os.path.join(BACKEND, "queuing", "main.py"), encoding="utf-8") as handle:
        source = handle.read()
    assert "order_by(QueueEntry.position).all()" in source


# ---------------------------------------------------------------------------
# Schema and migration
# ---------------------------------------------------------------------------

def test_the_model_carries_the_priority_columns():
    table = QueueEntry.__table__
    assert {"priority_level", "priority_reason", "priority_set_at",
            "priority_set_by", "priority_history"}.issubset(table.columns.keys())
    assert table.columns["priority_level"].nullable is False
    assert str(table.columns["priority_level"].server_default.arg) == "0"
    assert table.columns["priority_reason"].type.length == MAX_REASON_LENGTH


def test_the_migration_extends_the_current_head_and_is_idempotent():
    with open(MIGRATION, encoding="utf-8") as handle:
        source = handle.read()
    tree = ast.parse(source)
    assignments = {}
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            try:
                assignments[node.target.id] = ast.literal_eval(node.value)
            except (ValueError, SyntaxError):
                pass
    assert assignments["revision"] == "f2c8d1a4b907"
    assert assignments["down_revision"] == "e1b7c4a9d236"
    # Idempotent: the upgrade inspects the table and adds only missing columns,
    # so a second `upgrade head` is a no-op rather than an error.
    assert "get_columns" in source and "add_column" in source
    assert "has_table" in source


def test_the_migration_adds_only_the_five_priority_columns():
    with open(MIGRATION, encoding="utf-8") as handle:
        source = handle.read()
    for column in ("priority_level", "priority_reason", "priority_set_at",
                   "priority_set_by", "priority_history"):
        assert column in source
    # Nothing else is created or altered: no new table, no dropped column.
    assert "drop_table" not in source.split("def downgrade")[0]
    assert "create_table" not in source

