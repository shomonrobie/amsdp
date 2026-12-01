"""The facility clock, and the window where it disagrees with the runner — MP-33.

Run 64 began at 19:10 UTC and failed 55 ids across nine modules. Run 65, on the
same backend tree with the same code, began at 06:12 UTC and failed 31. Nothing
had been fixed in between: the run had simply left a window. Between **18:00 and
24:00 UTC** the runner's date — ``date.today()`` under the pinned ``TZ=UTC`` — is
still *yesterday* in Asia/Dhaka (UTC+6), so a fixture that dated a queue day from
the process clock seeded rows for a day the service, reading the facility clock,
never looked at. That is finding **O-MP33-4**, and it cost a day of debugging
because the suite's answer depended on the hour it was started.

Waiting for CI to happen to start inside that window is not a regression test, so
this module proves the same thing from frozen instants and from the source:

* the facility date runs one day ahead of the UTC date from 18:00 UTC until
  midnight, and agrees with it for the other eighteen hours;
* the fixtures fixed under O-MP33-4 resolve their day through
  ``operational_today`` and none of them reads the process clock for a day again;
* the runner keeps ``TZ=UTC`` pinned — the divergence being described is exactly
  "the runner's date is the UTC date", so un-pinning it would hide the bug rather
  than fix it.

No database and no server are involved: these are clock and source assertions, so
the module answers the same way at 03:00 and at 21:00 UTC — which is the point.
"""

import ast
import os
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from common import timeutil
from common.timeutil import DEFAULT_TZ, operational_today

BACKEND = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND.parent
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "ci.yml"

#: 19:30 UTC on 1 December 2026 — 01:30 on 2 December in Asia/Dhaka.  The two
#: calendar dates differ by exactly one day, as they do for six hours every day.
EVENING_UTC = datetime(2026, 12, 1, 19, 30, tzinfo=timezone.utc)
#: 06:00 UTC — 12:00 the same day in Asia/Dhaka: the dates agree.
MORNING_UTC = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)

#: Every fixture the day-coupling fix touched, plus the queue-day fixture that
#: run 64 named and no run outside the window could see.
DAY_COUPLED_FIXTURES = (
    "tests/test_dqds.py",
    "tests/test_multidisplay.py",
    "tests/test_sequence3.py",
    "tests/test_queue_priority.py",
    "tests/test_facility_doctor.py",
    "queuing/tests/test_queue.py",
    # Run 75's failure, added after it happened: the module asserts facility dates
    # for UTC+14 and UTC-11, and it read the process clock in the size of the gap.
    "patient/tests/test_patient_facility_day.py",
)


def _freeze(monkeypatch, instant, zone: str = DEFAULT_TZ) -> None:
    """Make ``common.timeutil`` believe the clock says *instant*.

    ``operational_today`` reads ``datetime.now(tz)``, so replacing the module's
    ``datetime`` is enough to freeze it — no clock library, no sleep, no waiting
    for 18:00 UTC.
    """
    class _FrozenDatetime(datetime):
        @classmethod
        def now(cls, tz=None):                      # noqa: D102 - tiny stub
            return instant if tz is None else instant.astimezone(tz)

    monkeypatch.setenv("AMSDP_FACILITY_TZ", zone)
    monkeypatch.setattr(timeutil, "datetime", _FrozenDatetime)



# ---------------------------------------------------------------------------
# The divergence itself
# ---------------------------------------------------------------------------

def test_the_facility_date_is_ahead_of_the_utc_date_in_the_evening(monkeypatch):
    """The exact disagreement that made run 64 fail and run 65 pass."""
    _freeze(monkeypatch, EVENING_UTC)

    assert EVENING_UTC.date() == date(2026, 12, 1)      # the runner's "today"
    assert operational_today() == date(2026, 12, 2)     # the facility's "today"


def test_the_two_dates_agree_for_the_rest_of_the_utc_day(monkeypatch):
    """So a run outside the window cannot see the bug at all."""
    _freeze(monkeypatch, MORNING_UTC)

    assert operational_today() == MORNING_UTC.date()


@pytest.mark.parametrize("hour, days_ahead", [(17, 0), (18, 1), (23, 1)])
def test_the_divergence_begins_at_18_utc_for_a_utc_six_facility(
        monkeypatch, hour, days_ahead):
    """18:00 UTC is 00:00 in Dhaka: the boundary is arithmetic, not luck."""
    instant = datetime(2026, 12, 1, hour, 0, tzinfo=timezone.utc)
    _freeze(monkeypatch, instant)

    assert (operational_today() - instant.date()).days == days_ahead


def test_a_west_of_utc_facility_diverges_in_the_other_direction(monkeypatch):
    """The rule is the facility's offset, not "Bangladesh being special"."""
    _freeze(monkeypatch, MORNING_UTC, zone="Pacific/Midway")   # UTC-11
    assert (operational_today() - MORNING_UTC.date()).days == -1


# ---------------------------------------------------------------------------
# The fixtures that paid for the lesson
# ---------------------------------------------------------------------------

def _process_clock_day_reads(path: Path) -> list:
    """Line numbers where the *process* clock answers "what day is it".

    Parsed rather than grepped: each of these modules still *mentions*
    ``date.today()`` in the comment that explains why it no longer calls it.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    hits = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)):
            continue
        base = node.func.value
        if not isinstance(base, ast.Name):
            continue
        # date.today()
        if node.func.attr == "today" and base.id == "date":
            hits.append(node.lineno)
        # datetime.now() with no zone: the runner's clock, not the facility's
        if (node.func.attr == "now" and base.id == "datetime"
                and not node.args and not node.keywords):
            hits.append(node.lineno)
    return hits


@pytest.mark.parametrize("relative_path", DAY_COUPLED_FIXTURES)
def test_the_day_coupled_fixtures_read_the_facility_clock(relative_path):
    path = BACKEND / relative_path
    assert not _process_clock_day_reads(path), relative_path
    assert "operational_today" in path.read_text(encoding="utf-8"), relative_path


def test_the_runner_pins_utc_so_the_divergence_stays_visible():
    """The bug lives between the runner's date and the facility's.

    Un-pinning ``TZ`` would make the two agree by accident on some runners and
    hide O-MP33-4 instead of fixing it, so the pin is part of the contract.
    """
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "TZ: UTC" in workflow
