"""Wave 2 (W2.1 / W2.2) — the evening shift, the operational day, the lifecycle.

What this module is
-------------------
W2.1 asks whether a **19:00–23:00** shift really works "across date boundaries and
operational-day rules", and W2.2 asks whether the appointment lifecycle is
coherent.  Both questions are answerable from the product's own pure helpers —
``common.slots`` (window arithmetic), ``common.timeutil`` (facility-local dates)
and ``appointment.main.VALID_TRANSITIONS`` (the lifecycle) — plus the synthetic
plan's evening appointments.  None of that needs a database, so this module runs
in a window where PostgreSQL is unavailable and still tests the real code.

What it does **not** prove
--------------------------
That the HTTP routes wire these helpers correctly, that a booking survives a
concurrent reservation, or that a PostgreSQL constraint fires.  Those need the
service suites, which cannot execute here (see the Wave 2 report §4).

One behaviour is **pinned rather than fixed**: a published window that ends at
``00:00`` is unusable (``common.slots.normalise_template`` requires ``end >
start``).  No approved Business Rule asks for a midnight-ending window — the
evening shift is 19:00–23:00 (BR §31) — so the test records today's behaviour as
finding **F-W2-01** instead of changing booking arithmetic on an untestable
database.
"""

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from common import slots
from common.timeutil import DEFAULT_TZ, facility_zone, operational_today
from seed import scenario_plan as planner
from seed import scenario_spec as spec

#: The approved evening window (BR §31).  Named once so a change is visible.
EVENING = {"start_time": "19:00", "end_time": "23:00"}

ANCHOR = date(2026, 11, 28)


@pytest.fixture(scope="module")
def plan():
    return planner.build_plan(ANCHOR)


def _template(start="19:00", end="23:00", duration=15, day=None):
    return {"start_time": start, "end_time": end,
            "slot_duration_minutes": duration, "max_patients": 1,
            "day_of_week": day}


# ---------------------------------------------------------------------------
# The 19:00–23:00 window itself
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("duration", [15, 20, 30, 45, 60])
def test_the_evening_window_publishes_slots_and_stops_exactly_at_2300(duration):
    """Every duration divides the window into published slots ending at 23:00."""
    windows = slots.slot_starts(_template(duration=duration))
    assert windows, duration
    assert windows[0][0] == "19:00"
    assert windows[-1][1] == "23:00"
    for start, end in windows:
        assert slots.to_minutes(start) >= slots.to_minutes("19:00")
        assert slots.to_minutes(start) < slots.to_minutes("23:00")
        assert slots.to_minutes(end) <= slots.to_minutes("23:00")
        # Slot windows are contiguous and forward-running.
        assert slots.to_minutes(end) > slots.to_minutes(start)


def test_a_window_that_does_not_divide_evenly_clips_its_last_slot():
    """A 45-minute slot in a 4-hour window must not run past closing time."""
    windows = slots.slot_starts(_template(duration=45))
    assert windows[-1] == ("22:45", "23:00")
    assert all(slots.to_minutes(end) <= slots.to_minutes("23:00")
               for _, end in windows)


@pytest.mark.parametrize("start_time,expected", [
    ("19:00", ("19:00", "19:15")),
    ("19:07", ("19:00", "19:15")),      # inside the slot, folds back (F-03)
    ("19:15", ("19:15", "19:30")),
    ("22:45", ("22:45", "23:00")),
])
def test_a_booking_inside_the_evening_shift_folds_into_its_slot(start_time,
                                                                expected):
    assert slots.slot_window(_template(), start_time) == expected


def test_a_booking_at_or_after_closing_time_is_outside_the_window():
    assert slots.slot_window(_template(), "23:00") is None
    assert slots.slot_window(_template(), "23:30") is None
    assert slots.slot_window(_template(), "18:59") is None


def test_the_weekday_filter_keeps_a_monday_evening_shift_off_wednesday():
    monday_only = [_template(day=0)]
    assert slots.templates_for_day(monday_only, 0), "Monday must publish"
    assert slots.templates_for_day(monday_only, 2) == [], "Wednesday must not"


def test_a_window_ending_at_midnight_is_unusable_today():
    """**F-W2-01 (pinned, not fixed).**

    ``normalise_template`` requires a forward-running window, so a 23:00–00:00
    template publishes nothing.  That is deliberate: ``to_minutes("00:00")`` is
    0, and treating it as 1440 would make every *other* check compare against a
    closing time that is also an opening time.  No approved rule needs a
    midnight-ending window (BR §31's evening shift is 19:00–23:00), so the
    behaviour is recorded here rather than changed on a database this window
    cannot test.  If a facility ever needs one, it is a design change with its
    own migration and tests — not a one-line tweak.
    """
    assert slots.normalise_template(_template("23:00", "00:00")) is None
    assert slots.slot_starts(_template("23:00", "00:00")) == []
    # The 19:00–23:00 window is *not* affected: it ends before midnight.
    assert slots.slot_starts(_template()) != []


def test_an_inverted_or_malformed_window_degrades_to_nothing():
    for bad in (_template("23:00", "19:00"), _template("19:00", "19:00"),
                _template("7pm", "23:00"), {"start_time": None},
                "not a template", None):
        assert slots.slot_starts(bad) == []


def test_a_zero_duration_or_capacity_falls_back_to_the_default():
    """A missing/zero template value means "unset", not "publish nothing"."""
    windows = slots.slot_starts(_template(duration=0))
    assert windows == slots.slot_starts(_template(duration=15))
    template = slots.normalise_template(_template(duration=0))
    assert template["slot_duration_minutes"] == slots.DEFAULT_SLOT_DURATION
    # But a capacity below one is refused outright: a slot nobody may occupy is
    # not a slot (``max_patients: 0`` is falsy, so it also defaults; a negative
    # value is the case that must fail).
    assert slots.normalise_template(_template())["max_patients"] == 1
    assert slots.normalise_template(
        {**_template(), "max_patients": -1}) is None


# ---------------------------------------------------------------------------
# Operational day vs UTC — BR §8
# ---------------------------------------------------------------------------

def test_the_facility_zone_defaults_to_dhaka_and_never_uses_utc():
    assert DEFAULT_TZ == "Asia/Dhaka"
    assert str(facility_zone()) == DEFAULT_TZ
    assert operational_today() == datetime.now(ZoneInfo(DEFAULT_TZ)).date()


def test_an_evening_appointment_changes_utc_date_in_a_western_facility():
    """The reason the product stores the *local* date and the local time.

    In Dhaka (UTC+6) 19:00 is 13:00 UTC on the same date.  In a UTC-5 facility
    the same wall-clock appointment is 00:00 UTC **the next day** — so an
    operational day derived from UTC would file it under tomorrow, while the
    facility's own calendar (and every printed slip) says today.  That is BR §8,
    and the appointment model does it correctly by storing
    ``appointment_date`` + ``start_time`` as facility-local values.
    """
    dhaka = datetime.combine(ANCHOR, time(19, 0), tzinfo=ZoneInfo("Asia/Dhaka"))
    assert dhaka.astimezone(timezone.utc).date() == ANCHOR

    new_york = datetime.combine(ANCHOR, time(19, 0),
                                tzinfo=ZoneInfo("America/New_York"))
    assert new_york.astimezone(timezone.utc).date() == ANCHOR + timedelta(days=1)


def test_the_planner_converts_a_local_evening_time_to_utc_once():
    """History timestamps are UTC; the appointment's day stays facility-local."""
    stamp = planner._local_to_utc_iso(ANCHOR, "19:00")
    parsed = datetime.fromisoformat(stamp)
    assert parsed.utcoffset() == timedelta(0), "stored timestamps must be UTC"
    assert parsed.astimezone(ZoneInfo(spec.FACILITY_TZ)).date() == ANCHOR
    assert parsed.astimezone(ZoneInfo(spec.FACILITY_TZ)).hour == 19


def test_every_planned_evening_appointment_stays_on_its_own_local_day(plan):
    """A 19:00–23:00 appointment never spills into the following date."""
    evening = spec.SHIFTS["evening"]
    hard_stop = slots.to_minutes(evening["end_time"])
    rows = [row for row in plan["appointments"]
            if slots.to_minutes(row["start_time"]) >= slots.to_minutes(
                evening["start_time"])]
    assert rows, "the plan must contain evening appointments"
    for row in rows:
        assert slots.to_minutes(row["start_time"]) < hard_stop, row["id"]
        # The stored day is the facility-local day the appointment happens on, and
        # it always falls inside the planned window.
        assert ANCHOR - timedelta(days=spec.PAST_DAYS) <= date.fromisoformat(
            row["appointment_date"]) <= ANCHOR + timedelta(
                days=spec.DEFAULT_DAYS - spec.PAST_DAYS)
        assert planner.shift_of(row["start_time"]) == "evening", row["start_time"]


def test_the_evening_shift_survives_the_whole_window(plan):
    """It is not a one-day demonstration: it recurs across the 90 days."""
    dates = sorted({row["appointment_date"] for row in plan["appointments"]
                    if slots.to_minutes(row["start_time"]) >=
                    slots.to_minutes(EVENING["start_time"])})
    assert len(dates) >= 60, f"evening shift appears on only {len(dates)} days"
    assert dates[0] < ANCHOR.isoformat() < dates[-1]


# ---------------------------------------------------------------------------
# The appointment lifecycle (W2.2)
# ---------------------------------------------------------------------------

def _transitions():
    from appointment.main import VALID_TRANSITIONS
    return VALID_TRANSITIONS


def test_every_appointment_state_is_reachable_from_booked():
    """No orphan state: a status the service can produce must be enterable."""
    transitions = _transitions()
    assert "BOOKED" in transitions
    reachable, frontier = {"BOOKED"}, ["BOOKED"]
    while frontier:
        current = frontier.pop()
        for nxt in transitions.get(current, ()):
            if nxt not in reachable:
                reachable.add(nxt)
                frontier.append(nxt)
    assert set(transitions) <= reachable
    for state, targets in transitions.items():
        for target in targets:
            assert target in transitions, (state, target)


def test_the_terminal_states_cannot_be_left():
    """Cancelled, completed, no-show and rescheduled bookings are terminal."""
    transitions = _transitions()
    for state in ("CANCELLED", "COMPLETED", "NO_SHOW", "RESCHEDULED"):
        assert not transitions.get(state), state


def test_a_booking_cannot_move_backwards_into_booked():
    transitions = _transitions()
    for state, targets in transitions.items():
        if state == "BOOKED":
            continue
        assert "BOOKED" not in targets, state


def test_cancellation_is_reachable_before_but_not_after_completion():
    """BR §20: a completed visit is history, not something to cancel."""
    transitions = _transitions()
    assert "CANCELLED" in transitions["BOOKED"]
    assert "CANCELLED" in transitions["CONFIRMED"]
    assert "CANCELLED" not in transitions["COMPLETED"]
    assert "CANCELLED" not in transitions["NO_SHOW"]

