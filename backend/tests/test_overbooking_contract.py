"""MP-13 / BR §22 — controlled overbooking: the rules that need no database.

What is proved here (and what is *not*)
---------------------------------------
These are **contract** tests.  They exercise every decision the overbooking
policy makes — is it enabled, what is the bounded allowance, does the booking fall
inside the configured doctor/branch/date scope, at which seat does the allowance
run out, which capability answers the question, and does the refusal explain
itself (BR §22.8) — by calling the modules directly, with no session and no
server process.

They deliberately do **not** claim the write path works.  Persistence, audit
rows, 403/404 answers, cross-tenant isolation and two requests racing for the last
surplus seat are exercised by ``test_overbooking_api.py``, which needs PostgreSQL
(environment item **B-5**).  A green run here means *the rules are right*, not
*the feature is verified* — the implementation report says the same thing in the
same words.

One property deserves naming: **the allowance raises a number; it does not bypass
a guard.**  The ceiling the guard computes is asserted here to equal the ceiling
the seat claim is told, so the database's unique-seat constraint keeps enforcing
it even when two transactions race (BR §22.7, §23.7).
"""

import os
import sys
from datetime import date, datetime

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from common.config import (DEFAULT_OVERBOOKING_ALLOWANCE,
                           DEFAULT_OVERBOOKING_ENABLED,
                           MAX_OVERBOOKING_ALLOWANCE, get_overbooking_config)
from common.models import Appointment
from common.permissions import (DELEGABLE_CAPABILITIES, PERMISSIONS,
                                check as permission_check)
from appointment.overbooking import (DISABLED, MAX_OVERBOOKING_ALLOWANCE as
                                     SERVICE_MAX, NOT_IN_BRANCH_SCOPE,
                                     NOT_IN_DATE_SCOPE, NOT_IN_DOCTOR_SCOPE,
                                     NOT_DISABLED, OVERBOOKING_CAPABILITY,
                                     disabled_message, effective_capacity,
                                     limit_message, out_of_scope_message,
                                     overbook_decision, refusal_message,
                                     resolve_allowance, scope_label)

BACKEND = os.path.join(os.path.dirname(__file__), "..")
MIGRATION = os.path.join(BACKEND, "alembic", "versions",
                         "b8e4c1a7d930_add_appointment_overbooking.py")
APPOINTMENT_MAIN = os.path.join(BACKEND, "appointment", "main.py")


def config(**overrides):
    """A stored ``appointment_config`` block with overbooking keys set."""
    block = {"overbooking_enabled": True, "overbooking_allowance": 1}
    block.update(overrides)
    return {"appointment_config": block}


def allowance(cfg, doctor_id="doc-1", branch_id="br-1", day="2026-12-01"):
    return resolve_allowance(get_overbooking_config(cfg), doctor_id=doctor_id,
                             branch_id=branch_id, appointment_date=day)


# ---------------------------------------------------------------------------
# BR §22.1 — configurable, and disabled unless somebody configured it
# ---------------------------------------------------------------------------

def test_overbooking_is_disabled_by_default():
    cfg = get_overbooking_config({})
    assert cfg["enabled"] is DEFAULT_OVERBOOKING_ENABLED is False
    assert cfg["allowance"] == DEFAULT_OVERBOOKING_ALLOWANCE
    assert allowance({}) == (0, DISABLED)


def test_an_unconfigured_organization_keeps_the_old_capacity_behaviour():
    """No config means allowance 0, which is the unchanged ``slot_full`` path."""
    decision = overbook_decision(normal_capacity=4, booked=4, allowance=0)
    assert decision["allowed"] is False
    assert decision["limit"] == 4


def test_the_allowance_is_clamped_to_the_platform_ceiling():
    cfg = get_overbooking_config(config(overbooking_allowance=99))
    assert cfg["allowance"] == MAX_OVERBOOKING_ALLOWANCE == SERVICE_MAX


def test_the_configured_allowance_is_used_as_given_within_the_ceiling():
    assert get_overbooking_config(config(overbooking_allowance=3))["allowance"] == 3
    assert allowance(config(overbooking_allowance=3))[0] == 3


def test_a_zero_or_negative_allowance_cannot_mean_unlimited():
    for value in (0, -4):
        assert get_overbooking_config(config(overbooking_allowance=value)
                                      )["allowance"] == 1
    assert allowance(config(overbooking_allowance=-4))[0] == 1


# ---------------------------------------------------------------------------
# BR §22.1/§22.2 — a corrupt block must never raise and never widen
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad", [
    {"overbooking_enabled": "yes"},
    {"overbooking_enabled": 1},
    {"overbooking_enabled": None},
    {"overbooking_allowance": "many"},
    {"overbooking_allowance": None},
    {"overbooking_allowance": 4.99},
    {"overbooking_doctor_ids": "doc-1"},
    {"overbooking_doctor_ids": [None, 7, "  "]},
    {"overbooking_branch_id": 42},
    {"overbooking_date_from": "not-a-date"},
    {"overbooking_date_to": [2026, 12, 1]},
])
def test_a_malformed_block_never_raises(bad):
    cfg = get_overbooking_config(config(**bad))
    assert isinstance(cfg["allowance"], int)
    assert 1 <= cfg["allowance"] <= MAX_OVERBOOKING_ALLOWANCE
    assert isinstance(cfg["doctor_ids"], list)
    assert isinstance(cfg["branch_id"], str)


def test_a_truthy_string_cannot_switch_overbooking_on():
    """``"yes"``, ``1`` and their friends are the classic config accidents."""
    for value in ("yes", "true", 1, [True]):
        assert get_overbooking_config(config(overbooking_enabled=value)
                                      )["enabled"] is False
        assert allowance(config(overbooking_enabled=value)) == (0, DISABLED)


def test_a_block_that_is_not_a_mapping_falls_back_to_disabled():
    assert get_overbooking_config({"appointment_config": ["nonsense"]}
                                  )["enabled"] is False
    assert get_overbooking_config(None)["enabled"] is False


def test_an_unreadable_date_bound_disables_the_allowance_rather_than_widening_it():
    cfg = config(overbooking_date_from="31/12/2026")
    assert get_overbooking_config(cfg)["invalid"] is True
    assert allowance(cfg) == (0, DISABLED)


# ---------------------------------------------------------------------------
# BR §22.3 — the scope: organization (by config), doctor, branch, date
# ---------------------------------------------------------------------------

def test_an_unrestricted_scope_covers_every_doctor_branch_and_day():
    cfg = config()
    assert allowance(cfg, doctor_id="any", branch_id="any",
                     day="2020-01-01") == (1, NOT_DISABLED)


def test_a_doctor_scope_covers_only_the_named_doctors():
    cfg = config(overbooking_doctor_ids=["doc-1", "doc-2"])
    assert allowance(cfg, doctor_id="doc-2") == (1, NOT_DISABLED)
    assert allowance(cfg, doctor_id="doc-9") == (0, NOT_IN_DOCTOR_SCOPE)


def test_a_branch_scope_covers_only_the_named_branch():
    cfg = config(overbooking_branch_id="br-1")
    assert allowance(cfg, branch_id="br-1") == (1, NOT_DISABLED)
    assert allowance(cfg, branch_id="br-2") == (0, NOT_IN_BRANCH_SCOPE)
    assert allowance(cfg, branch_id="") == (0, NOT_IN_BRANCH_SCOPE)


def test_a_date_window_is_inclusive_at_both_ends():
    cfg = config(overbooking_date_from="2026-12-01",
                 overbooking_date_to="2026-12-03")
    assert allowance(cfg, day="2026-12-01") == (1, NOT_DISABLED)
    assert allowance(cfg, day="2026-12-03") == (1, NOT_DISABLED)
    assert allowance(cfg, day="2026-11-30") == (0, NOT_IN_DATE_SCOPE)
    assert allowance(cfg, day="2026-12-04") == (0, NOT_IN_DATE_SCOPE)


def test_an_open_ended_window_covers_only_its_side():
    after = config(overbooking_date_from="2026-12-01")
    assert allowance(after, day="2030-01-01") == (1, NOT_DISABLED)
    assert allowance(after, day="2026-11-30") == (0, NOT_IN_DATE_SCOPE)
    until = config(overbooking_date_to="2026-12-01")
    assert allowance(until, day="2020-01-01") == (1, NOT_DISABLED)
    assert allowance(until, day="2026-12-02") == (0, NOT_IN_DATE_SCOPE)


def test_a_date_object_and_a_date_string_resolve_the_same_way():
    cfg = config(overbooking_date_from="2026-12-01")
    assert resolve_allowance(get_overbooking_config(cfg), doctor_id="d",
                             branch_id="b",
                             appointment_date=date(2026, 12, 2)) == (1, NOT_DISABLED)
    assert resolve_allowance(get_overbooking_config(cfg), doctor_id="d",
                             branch_id="b",
                             appointment_date=datetime(2026, 12, 2, 9, 30)
                             ) == (1, NOT_DISABLED)


def test_scope_dimensions_combine_and_the_narrowest_wins():
    cfg = config(overbooking_doctor_ids=["doc-1"],
                 overbooking_branch_id="br-1",
                 overbooking_date_from="2026-12-01",
                 overbooking_date_to="2026-12-31")
    assert allowance(cfg) == (1, NOT_DISABLED)
    assert allowance(cfg, doctor_id="doc-2")[1] == NOT_IN_DOCTOR_SCOPE
    assert allowance(cfg, branch_id="br-2")[1] == NOT_IN_BRANCH_SCOPE
    assert allowance(cfg, day="2027-01-01")[1] == NOT_IN_DATE_SCOPE


def test_the_scope_label_says_what_is_configured():
    assert scope_label(get_overbooking_config({})) == (
        "doctors: all; branch: all; dates: all")
    cfg = get_overbooking_config(config(overbooking_doctor_ids=["doc-1"],
                                        overbooking_branch_id="br-1",
                                        overbooking_date_from="2026-12-01",
                                        overbooking_date_to="2026-12-31"))
    assert scope_label(cfg) == ("doctors: doc-1; branch: br-1; "
                                "dates: 2026-12-01..2026-12-31")


# ---------------------------------------------------------------------------
# BR §22.6/§22.7 + §23.7 — the arithmetic, and the ceiling the database keeps
# ---------------------------------------------------------------------------

def test_a_booking_inside_normal_capacity_is_not_an_overbooking():
    decision = overbook_decision(normal_capacity=4, booked=2, allowance=2)
    assert decision["allowed"] is True
    assert decision["seat"] == 3
    assert decision["is_overbook"] is False
    assert decision["extra_used"] == 0


def test_the_first_surplus_seat_is_seat_capacity_plus_one():
    decision = overbook_decision(normal_capacity=4, booked=4, allowance=2)
    assert decision["allowed"] is True
    assert decision["seat"] == 5
    assert decision["is_overbook"] is True
    assert decision["extra_used"] == 1
    assert decision["extra_remaining"] == 1


def test_the_allowance_is_the_exact_number_of_extra_patients():
    allowance_two = 2
    seats = [overbook_decision(normal_capacity=1, booked=booked,
                               allowance=allowance_two)["allowed"]
             for booked in range(4)]
    # capacity 1 + allowance 2 = seats 1,2,3 bookable; the fourth is refused.
    assert seats == [True, True, True, False]


def test_the_ceiling_never_exceeds_capacity_plus_the_allowance():
    for capacity in (1, 2, 4, 10):
        for extra in (0, 1, 3, MAX_OVERBOOKING_ALLOWANCE):
            limit = overbook_decision(normal_capacity=capacity, booked=0,
                                      allowance=extra)["limit"]
            assert limit == capacity + extra
            assert overbook_decision(normal_capacity=capacity, booked=limit,
                                     allowance=extra)["allowed"] is False
            assert overbook_decision(normal_capacity=capacity, booked=limit - 1,
                                     allowance=extra)["allowed"] is True


def test_the_walk_in_reserve_narrows_the_base_the_allowance_is_added_to():
    """The reservation is not a loophole: the allowance is added to what is
    actually bookable, exactly as ``_guard_slot`` has always charged capacity."""
    assert effective_capacity(4, 0) == 4
    assert effective_capacity(4, 2) == 2
    assert effective_capacity(1, 3) == 1        # never below one
    decision = overbook_decision(normal_capacity=effective_capacity(4, 2),
                                 booked=2, allowance=1)
    assert decision["limit"] == 3
    assert decision["seat"] == 3 and decision["is_overbook"] is True


def test_concurrent_claims_cannot_exceed_the_permitted_capacity():
    """A simulation of the arithmetic the constraint enforces (BR §23.7).

    The database guarantee is the unique seat number in ``slot_allocations``
    (``test_overbooking_api.py`` exercises it with real threads).  This asserts
    the *ceiling* the guard hands that guarantee: at most ``capacity + allowance``
    bookable seats, with no gap in the numbering that would let a request claim a
    seat above it.
    """
    capacity, extra = 3, 2
    seen = set()
    for attempt in range(20):                     # 20 concurrent requests
        decision = overbook_decision(normal_capacity=capacity, booked=len(seen),
                                     allowance=extra)
        if not decision["allowed"]:
            continue
        assert 1 <= decision["seat"] <= capacity + extra
        assert decision["seat"] not in seen       # no two requests, one seat
        seen.add(decision["seat"])
    assert seen == {1, 2, 3, 4, 5}                # exactly capacity + allowance
    assert len(seen) == capacity + extra


def test_extra_remaining_counts_down_and_never_goes_negative():
    remaining = [overbook_decision(normal_capacity=2, booked=booked,
                                   allowance=2)["extra_remaining"]
                 for booked in range(2, 4)]
    assert remaining == [1, 0]
    refused = overbook_decision(normal_capacity=2, booked=4, allowance=2)
    assert refused["extra_remaining"] == 0 and refused["allowed"] is False


# ---------------------------------------------------------------------------
# BR §22.4 — who may exceed capacity
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("role", ["receptionist", "doctor", "assistant"])
def test_the_booking_roles_cannot_exceed_capacity(role):
    """The people who book are exactly the people who may not overbook."""
    assert permission_check(OVERBOOKING_CAPABILITY, role) is False
    assert "appointment.*" not in PERMISSIONS[role]


@pytest.mark.parametrize("role", ["branch_admin", "org_admin", "super_admin"])
def test_the_administrative_roles_may(role):
    """BR §22.2: the role that configures the limit is the role that may reach it."""
    assert permission_check(OVERBOOKING_CAPABILITY, role) is True


def test_the_capability_is_not_grantable_while_that_decision_is_open():
    """O-W5.2-2, recorded rather than assumed.

    BR §22.4 says "only authorized users"; it does not say whether a facility may
    delegate the capability to a named receptionist.  Until the owner decides, the
    closed delegable list (``DELEGABLE_CAPABILITIES``) is left exactly as it was,
    so a grant cannot hand out the ability to exceed capacity.
    """
    assert OVERBOOKING_CAPABILITY not in DELEGABLE_CAPABILITIES
    assert "appointment.create_unscheduled" in DELEGABLE_CAPABILITIES


def test_an_unknown_role_holds_nothing():
    assert permission_check(OVERBOOKING_CAPABILITY, "no_such_role") is False


# ---------------------------------------------------------------------------
# BR §22.8 — every refusal explains itself
# ---------------------------------------------------------------------------

def test_the_disabled_refusal_says_so_and_quotes_the_capacity():
    message = disabled_message(4)
    assert message.startswith("overbooking_disabled: ")
    assert "capacity 4" in message
    assert "administrator" in message


def test_the_out_of_scope_refusal_names_the_dimension():
    assert "not permitted for this doctor" in out_of_scope_message(
        NOT_IN_DOCTOR_SCOPE, 2)
    assert "not permitted for this branch" in out_of_scope_message(
        NOT_IN_BRANCH_SCOPE, 2)
    assert "not permitted for this date" in out_of_scope_message(
        NOT_IN_DATE_SCOPE, 2)
    assert all(m.startswith("overbooking_not_in_scope: ")
               for m in (out_of_scope_message(NOT_IN_DOCTOR_SCOPE, 1),
                         out_of_scope_message(NOT_IN_BRANCH_SCOPE, 1),
                         out_of_scope_message(NOT_IN_DATE_SCOPE, 1)))


def test_the_limit_refusal_quotes_capacity_allowance_and_usage():
    message = limit_message(normal_capacity=3, allowance=2, booked=5)
    assert message.startswith("overbook_limit: ")
    for fragment in ("capacity 3", "allowance of 2", "5 booked"):
        assert fragment in message


def test_each_reason_selects_its_own_refusal():
    assert refusal_message(reason=DISABLED, capacity=1) == disabled_message(1)
    assert refusal_message(reason=NOT_IN_DOCTOR_SCOPE, capacity=1
                           ) == out_of_scope_message(NOT_IN_DOCTOR_SCOPE, 1)


def test_the_three_refusal_prefixes_are_distinct():
    """The browser maps a refusal by prefix, so they may not collide."""
    prefixes = {disabled_message(1).split(":")[0],
                out_of_scope_message(NOT_IN_DOCTOR_SCOPE, 1).split(":")[0],
                limit_message(normal_capacity=1, allowance=1, booked=2
                              ).split(":")[0]}
    assert prefixes == {"overbooking_disabled", "overbooking_not_in_scope",
                        "overbook_limit"}


# ---------------------------------------------------------------------------
# Wiring — the guarantee that the three paths enforce one rule
# ---------------------------------------------------------------------------

def _appointment_source() -> str:
    with open(APPOINTMENT_MAIN, encoding="utf-8") as handle:
        return handle.read()


def test_every_capacity_consuming_path_passes_the_allowance():
    """BR §22 + requirement: booking, reschedule and transfer share one guard."""
    source = _appointment_source()
    assert source.count("overbook=overbook") == 3
    assert source.count("_overbook_plan(") == 4      # definition + 3 call sites
    assert source.count("_overbook_gate(") == 4      # definition + 3 call sites
    assert source.count("_apply_overbooking(") == 4  # definition + 3 call sites


def test_the_guard_raises_the_ceiling_instead_of_skipping_the_check():
    source = _appointment_source()
    assert 'slot["claim_capacity"] = decision["limit"]' in source
    assert '(slot or {}).get("claim_capacity")' in source
    # The three refusals are still refusals: no path returns a full slot as free.
    assert source.count('f"slot_full: capacity {effective} reached for the "') == 1


def test_the_pre_existing_capacity_refusal_text_is_unchanged():
    """Requirement: the default must not change.  The frontend maps this string."""
    source = _appointment_source()
    assert '{booked} booked, 0 free) — choose another slot"' in source


def test_the_capability_check_happens_before_any_database_work():
    source = _appointment_source()
    for route in ("def create_appointment(", "def reschedule_appointment(",
                  "def transfer_appointment("):
        start = source.index(route)
        end = source.index("session = SessionFactory()", start)
        window = source[start:end]
        assert "_overbook_gate(" in window, route


# ---------------------------------------------------------------------------
# Schema — the record BR §22.6 asks for, and the constraint it must not relax
# ---------------------------------------------------------------------------

def test_the_model_stores_the_overbooking_marker_and_reason():
    assert Appointment.__table__.c.is_overbook.nullable is False
    assert str(Appointment.__table__.c.is_overbook.server_default.arg).lower() in (
        "false", "0")
    assert Appointment.__table__.c.overbook_reason.type.length == 200


def test_the_seat_allocation_uniqueness_is_untouched():
    """The database guarantee that makes overbooking concurrency-safe."""
    from common.models import SlotAllocation
    constraints = [c for c in SlotAllocation.__table__.constraints
                   if getattr(c, "columns", None) is not None]
    unique_sets = {tuple(sorted(col.name for col in c.columns))
                   for c in constraints
                   if c.__class__.__name__ in ("UniqueConstraint", "PrimaryKeyConstraint")}
    assert ("appointment_date", "doctor_id", "seat_number", "slot_key") in unique_sets


def test_the_migration_is_additive_and_chained_to_the_current_head():
    with open(MIGRATION, encoding="utf-8") as handle:
        source = handle.read()
    assert "revision: str = 'b8e4c1a7d930'" in source
    assert "down_revision: Union[str, Sequence[str], None] = 'f2c8d1a4b907'" in source
    assert "TABLE = 'appointments'" in source
    assert "'is_overbook'" in source and "'overbook_reason'" in source
    # Forward-only and idempotent: only additive column work, guarded by a check.
    assert "op.add_column" in source
    assert "inspector.has_table" in source
    assert "has_column" in source or "get_columns" in source
    assert "op.drop_table" not in source and "op.drop_constraint" not in source
