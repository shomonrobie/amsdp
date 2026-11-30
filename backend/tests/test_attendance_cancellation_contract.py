"""MP-14 / MP-15 — no-show grace, late arrival and the cancellation deadline,
proved where no database is needed.

What is proved here
-------------------
BR §20, §21 and §19 are rules about *time*, and time is the one thing a test can
control completely: ``evaluate`` takes the "now" it is given, so every boundary
minute can be asserted without a clock, a scheduler or a database.

That is also the safety property. Nothing in this service can move an appointment
to ``NO_SHOW`` except an authorised staff request (§20.4); the pure module
computes an indication and returns it, and the structural assertions at the bottom
pin that — one writer of ``NO_SHOW``, one status-write helper, and no way for a
request body to inject the numbers that land in the audit trail.

What is **not** proved here: that the routes persist, refuse and audit as
described. ``test_attendance_cancellation_api.py`` is that evidence and needs
PostgreSQL (environment item **B-5**).
"""

import os
import sys
from datetime import date, datetime, timezone, timedelta

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from appointment import attendance, cancellation
from common.config import (DEFAULT_CANCELLATION_CUTOFF_MINUTES,
                           DEFAULT_LATE_GRACE_MINUTES,
                           DEFAULT_NO_SHOW_GRACE_MINUTES,
                           MAX_CANCELLATION_CUTOFF_MINUTES,
                           MAX_LATE_GRACE_MINUTES, MAX_NO_SHOW_GRACE_MINUTES,
                           get_attendance_config, get_cancellation_config)
from common.permissions import (DELEGABLE_CAPABILITIES, check as permission_check)

BACKEND = os.path.join(os.path.dirname(__file__), "..")
APPOINTMENT_MAIN = os.path.join(BACKEND, "appointment", "main.py")

DAY = date(2031, 6, 2)


def at_hour(hour, minute=0):
    """A facility-local "now" on the fixture day."""
    return datetime.combine(DAY, datetime.min.time()).replace(hour=hour,
                                                              minute=minute)


def state(minutes_overdue, *, status="CONFIRMED", grace=15, late_grace=0):
    return attendance.evaluate(
        status=status, appointment_date=DAY, start_time="09:00",
        now=at_hour(9) + timedelta(minutes=minutes_overdue),
        no_show_grace_minutes=grace, late_grace_minutes=late_grace)


# ---------------------------------------------------------------------------
# BR §20.1/§20.2 — the grace period, at its boundaries
# ---------------------------------------------------------------------------

def test_the_grace_defaults_are_the_documented_ones():
    cfg = get_attendance_config({})
    assert cfg["no_show_grace_minutes"] == DEFAULT_NO_SHOW_GRACE_MINUTES == 15
    assert cfg["late_grace_minutes"] == DEFAULT_LATE_GRACE_MINUTES == 0


def test_before_the_appointment_nothing_is_flagged():
    result = state(-30)
    assert result["applicable"] is True
    assert result["minutes_overdue"] == 0
    assert result["late"] is False
    assert result["potential_no_show"] is False
    # A zero late-grace must not make a patient "late" before they were due.
    assert state(-30, grace=0, late_grace=0)["late"] is False


def test_one_minute_before_the_grace_nothing_is_flagged():
    result = state(14, grace=15)
    assert result["potential_no_show"] is False
    assert result["minutes_overdue"] == 14


def test_exactly_at_the_grace_the_potential_flag_appears():
    """BR §20.2 — "after scheduled time plus grace", inclusive at the boundary."""
    assert state(15, grace=15)["potential_no_show"] is True


def test_the_flag_survives_beyond_the_grace():
    assert state(600, grace=15)["potential_no_show"] is True


def test_a_zero_grace_flags_at_the_scheduled_minute():
    result = state(0, grace=0)
    assert result["potential_no_show"] is True


def test_the_late_indicator_follows_its_own_grace():
    """BR §21.1–§21.2/§21.6 — a separate number from the no-show grace."""
    assert state(0, grace=99, late_grace=5)["late"] is False
    assert state(5, grace=99, late_grace=5)["late"] is True
    # BR §21.6: an unconfigured late grace is zero, not "no indicator".
    assert state(0, grace=99, late_grace=0)["late"] is True


def test_lateness_alone_never_implies_a_no_show():
    """BR §20.3/§21.3 — the two indications are independent."""
    result = state(10, grace=60, late_grace=5)
    assert result["late"] is True
    assert result["potential_no_show"] is False


# ---------------------------------------------------------------------------
# BR §20.3/§20.5 — when the question does not apply at all
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("status", ["CHECKED_IN", "IN_QUEUE", "IN_CONSULTATION"])
def test_a_present_patient_is_never_flagged(status):
    result = state(600, status=status)
    assert result["applicable"] is False
    assert result["potential_no_show"] is False
    assert attendance.inapplicable_reason(status=status, appointment_date=DAY,
                                         start_time="09:00") == "present"


@pytest.mark.parametrize("status", ["COMPLETED", "CANCELLED", "NO_SHOW",
                                    "RESCHEDULED"])
def test_a_closed_record_is_never_flagged(status):
    result = state(600, status=status)
    assert result["applicable"] is False
    assert attendance.inapplicable_reason(status=status, appointment_date=DAY,
                                         start_time="09:00") == "closed"


def test_an_appointment_with_no_start_time_has_no_grace_to_measure():
    result = attendance.evaluate(status="BOOKED", appointment_date=DAY,
                                 start_time=None, now=at_hour(23),
                                 no_show_grace_minutes=15,
                                 late_grace_minutes=0)
    assert result["applicable"] is False
    assert attendance.inapplicable_reason(status="BOOKED",
                                          appointment_date=DAY,
                                          start_time=None) == "no_slot"


def test_an_unreadable_start_time_is_not_guessed():
    assert attendance.scheduled_at(DAY, "half past nine") is None
    assert attendance.scheduled_at(DAY, None) is None
    assert attendance.scheduled_at(None, "09:00") is None
    assert attendance.scheduled_at(DAY, "09:00") == at_hour(9)


def test_a_timezone_aware_now_is_compared_on_the_facility_clock():
    """``operational_now`` is tz-aware; the stored appointment is local wall clock.

    Subtracting one from the other without dropping the zone would file a 09:00
    appointment in Dhaka as six hours early.  The two spellings must agree.
    """
    aware = at_hour(9, 20).replace(tzinfo=timezone.utc)
    aware_result = attendance.evaluate(
        status="CONFIRMED", appointment_date=DAY, start_time="09:00", now=aware,
        no_show_grace_minutes=15, late_grace_minutes=0)
    naive_result = state(20)
    assert aware_result == naive_result


def test_the_refusals_name_the_numbers_and_the_next_step():
    early = attendance.too_early_message(15, 4)
    assert early.startswith("no_show_too_early: ")
    assert "15 minute(s)" in early
    assert "11 to go" in early
    assert "cancel" in early
    for reason in ("closed", "present", "no_slot"):
        message = attendance.not_applicable_message(reason)
        assert message.startswith("no_show_not_applicable: ")
        assert message.strip().endswith(("changed", "present patient",
                                         "to measure"))


# ---------------------------------------------------------------------------
# BR §19 — the cancellation deadline
# ---------------------------------------------------------------------------

def cancel(minutes_to_start, *, cutoff=30, start_time="09:00"):
    return cancellation.evaluate(
        appointment_date=DAY, start_time=start_time,
        now=at_hour(9) + timedelta(minutes=-minutes_to_start),
        cutoff_minutes=cutoff)


def test_no_configured_deadline_means_cancel_any_time():
    """BR §19.8 — the default must not refuse what used to be allowed."""
    assert DEFAULT_CANCELLATION_CUTOFF_MINUTES == 0
    result = cancel(1, cutoff=0)
    assert result["deadline_applies"] is False
    assert result["late"] is False
    assert result["reason"] == "no_deadline"


def test_outside_the_deadline_is_an_ordinary_cancellation():
    result = cancel(45, cutoff=30)
    assert result["deadline_applies"] is True
    assert result["late"] is False
    assert result["minutes_to_start"] == 45


def test_the_deadline_boundary_itself_is_still_allowed():
    """The deadline is the last moment a cancellation is ordinary: at exactly the
    cutoff the appointment is not yet "inside" it; one minute nearer, it is."""
    assert cancel(30, cutoff=30)["late"] is False
    assert cancel(29, cutoff=30)["late"] is True


def test_a_start_in_the_past_is_late():
    result = cancel(-90, cutoff=30)
    assert result["late"] is True
    assert result["minutes_to_start"] == -90


def test_an_appointment_with_no_start_time_has_no_deadline_to_breach():
    result = cancellation.evaluate(appointment_date=DAY, start_time=None,
                                   now=at_hour(9), cutoff_minutes=30)
    assert result["deadline_applies"] is False
    assert result["reason"] == "no_slot"


def test_the_late_refusal_names_the_capability_the_cutoff_and_the_timing():
    message = cancellation.late_message(cutoff_minutes=30, minutes_to_start=12)
    assert message.startswith("late_cancellation_requires_capability: ")
    assert "deadline is 30 minute(s)" in message
    assert "starts in 12 minute(s)" in message
    assert "appointment.cancel_late" in message
    past = cancellation.late_message(cutoff_minutes=30, minutes_to_start=-8)
    assert "scheduled 8 minute(s) ago" in past


# ---------------------------------------------------------------------------
# The configuration readers — bounded, never raising, never widening
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad", ["soon", None, 4.9, [], {}, -5])
def test_a_malformed_grace_falls_back_rather_than_raising(bad):
    cfg = get_attendance_config(
        {"appointment_config": {"no_show_grace_minutes": bad,
                                "late_grace_minutes": bad}})
    assert isinstance(cfg["no_show_grace_minutes"], int)
    assert isinstance(cfg["late_grace_minutes"], int)
    assert cfg["no_show_grace_minutes"] >= 0
    assert cfg["late_grace_minutes"] >= 0


def test_a_grace_above_the_ceiling_is_clamped():
    cfg = get_attendance_config(
        {"appointment_config": {"no_show_grace_minutes": 9999,
                                "late_grace_minutes": 9999}})
    assert cfg["no_show_grace_minutes"] == MAX_NO_SHOW_GRACE_MINUTES
    assert cfg["late_grace_minutes"] == MAX_LATE_GRACE_MINUTES


def test_zero_is_preserved_for_both_graces():
    """BR §21.6 gives zero a meaning, so it must not be normalised away."""
    cfg = get_attendance_config(
        {"appointment_config": {"no_show_grace_minutes": 0,
                                "late_grace_minutes": 0}})
    assert cfg["no_show_grace_minutes"] == 0
    assert cfg["late_grace_minutes"] == 0


def test_the_cancellation_cutoff_is_bounded_and_zero_is_meaningful():
    assert get_cancellation_config({})["cutoff_minutes"] == 0
    assert get_cancellation_config(
        {"appointment_config": {"cancellation_cutoff_minutes": 99999}}
    )["cutoff_minutes"] == MAX_CANCELLATION_CUTOFF_MINUTES
    assert get_cancellation_config(
        {"appointment_config": {"cancellation_cutoff_minutes": "never"}}
    )["cutoff_minutes"] == DEFAULT_CANCELLATION_CUTOFF_MINUTES


def test_a_non_object_policy_block_reads_as_the_defaults():
    for block in (["nonsense"], "text", 7):
        assert get_attendance_config({"appointment_config": block}
                                     )["no_show_grace_minutes"] == \
            DEFAULT_NO_SHOW_GRACE_MINUTES
        assert get_cancellation_config({"appointment_config": block}
                                       )["cutoff_minutes"] == 0


# ---------------------------------------------------------------------------
# BR §19.4/§20.4 — who may confirm and who may cancel late
# ---------------------------------------------------------------------------

def test_the_elevated_capability_is_held_by_the_roles_that_configure_it():
    for role in ("branch_admin", "org_admin", "super_admin"):
        assert permission_check(cancellation.LATE_CANCELLATION_CAPABILITY,
                                role) is True
    for role in ("receptionist", "doctor", "assistant"):
        assert permission_check(cancellation.LATE_CANCELLATION_CAPABILITY,
                                role) is False


def test_the_elevated_capability_is_not_delegable_while_that_is_open():
    """O-W5.4-1 — BR §19.4 says "according to facility configuration" about the
    deadline, not about who may be granted the exception.  Left closed."""
    assert cancellation.LATE_CANCELLATION_CAPABILITY not in DELEGABLE_CAPABILITIES


def test_no_new_capability_was_added_for_the_no_show_confirmation():
    """BR §20.4 says "authorised staff".  The existing ``appointment.modify`` is
    that authorisation and is already enforced by the route; inventing
    ``appointment.no_show`` would have been vocabulary the rule never used."""
    from common.permissions import PERMISSIONS
    for role in PERMISSIONS:
        assert not any("no_show" in cap for cap in PERMISSIONS[role])


# ---------------------------------------------------------------------------
# Structural: one writer of NO_SHOW, and no client-supplied audit numbers
# ---------------------------------------------------------------------------

def _source() -> str:
    with open(APPOINTMENT_MAIN, encoding="utf-8") as handle:
        return handle.read()


def test_only_the_no_show_route_sets_the_status():
    source = _source()
    # One transition to NO_SHOW in the whole service, and it is the staff route.
    assert source.count('new_status="NO_SHOW"') == 1
    assert source.count('"NO_SHOW"') >= 1
    # Nothing schedules it: no background task, no startup hook that writes it.
    assert "background" not in source.lower().replace("background-color", "")


def test_the_status_payload_exposes_no_audit_detail_field():
    """A client must not be able to write the numbers that land in the trail."""
    from appointment.main import AppointmentStatusUpdate
    assert "detail" not in AppointmentStatusUpdate.model_fields


def test_both_policy_routes_carry_their_numbers_into_the_single_write():
    source = _source()
    assert source.count('"cancellation_cutoff_minutes":') == 1
    assert source.count('"no_show_grace_minutes":') == 1
    assert source.count("detail={") == 2      # cancel and no-show


def test_the_attendance_read_route_is_scoped_and_read_only():
    source = _source()
    start = source.index("def appointment_attendance(")
    window = source[start:source.index("@app.", start)]
    assert "organization_id == auth.organization_id" in window
    assert "branch_accessible(" in window
    assert "404" in window
    assert "session.commit()" not in window


def test_the_two_fixed_status_routes_take_a_reason_and_never_a_status():
    """The documented body is ``{"reason": ...}`` (implementation report §4).

    Both routes fix the status themselves, so a ``status`` field would be
    ignored. Declaring the general status payload here made the documented body
    answer ``422 body.status Field required`` — the two API suites that assert
    this had never been executed until CI ran them (register §50).
    """
    from appointment.main import AppointmentReasonRequest

    assert set(AppointmentReasonRequest.model_fields) == {"reason", "actor"}
    assert AppointmentReasonRequest(reason="no answer").reason == "no answer"
    assert AppointmentReasonRequest().reason == ""

    source = _source()
    for route in ("def cancel_appointment(", "def mark_no_show("):
        start = source.index(route)
        signature = source[start:source.index("):", start)]
        assert "data: AppointmentReasonRequest" in signature, route
        assert "AppointmentStatusUpdate" not in signature, route
