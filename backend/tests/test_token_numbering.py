"""MP-11 / W3.4 — configurable token numbering; findings F-W1-01 and F-W1-03.

What this module is
-------------------
W1.1's report raised two findings about tokens and both were deferred to MP-11:

* **F-W1-01** ``token_for()`` takes its prefix from ``doctor_id[:6]``, so doctors
  whose ids share six characters issue the *same* token string on the same day.
  The synthetic dataset makes it concrete: all fourteen doctors are
  ``scn-dr-111``…``scn-dr-314``, so all fourteen publish ``T-SCN-DR-001``.
* **F-W1-03** ``queue_entries.token`` has no UNIQUE constraint, so the guarantee
  is the atomic counter plus application discipline — and MP-11 says a constraint
  may be added only *after* a duplicate pre-check.

This module tests the surface that answers both **without** changing a single
issued token: :func:`common.queue_tokens.resolve_numbering`,
:func:`~common.queue_tokens.numbering_prefix`,
:func:`~common.queue_tokens.prefix_collisions`,
:func:`~common.queue_tokens.duplicate_tokens`, and the allocator's pass-through.

What it does not prove — and says so
------------------------------------
* **Continuous numbering is not implemented.** It needs a per-doctor serial that
  outlives the day, which is a new counter and therefore a migration. The
  allocator **refuses** it by name instead of quietly issuing a daily token.
* **Room-scoped numbering is deferred** (DQD-002 / D-08); the queue model carries
  no room.
* **No UNIQUE constraint is added** to ``queue_entries.token``. The pre-check
  exists; the migration needs PostgreSQL, which this host does not have, so the
  constraint stays a documented plan rather than an unverified schema change.
"""

from datetime import date

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

import common.models                                             # noqa: F401
from common.database import Base
from common.queue_tokens import (NumberingError, TOKEN_NUMBERING_DEFAULTS,
                                 allocate_daily_token, duplicate_tokens,
                                 numbering_prefix, prefix_collisions,
                                 prefix_for, resolve_numbering, token_for)
from seed import scenario_spec as spec

DAY = date(2026, 11, 28)

#: The fourteen synthetic doctor ids — the case F-W1-01 was raised on.
SYNTHETIC_DOCTORS = [row["id"] for row in spec.DOCTORS]


def _sqlite_session():
    """A scratch database from the product metadata (PostgreSQL-only indexes
    degraded during DDL only — the same limitation the writer harness records)."""
    engine = create_engine("sqlite://")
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
    return Session(engine)


# ---------------------------------------------------------------------------
# F-W1-01: the collision, and the surface that removes it
# ---------------------------------------------------------------------------

def test_the_legacy_token_format_is_unchanged():
    """No issued token may change: the default path is byte-identical."""
    assert token_for("demo-dr-002", 7) == "T-DEMO-D-007"
    assert token_for("demo-dr-002", 7, None, 3) == "T-DEMO-D-007"
    assert prefix_for("demo-dr-002") == "DEMO-D"


def test_every_synthetic_doctor_collides_on_the_default_prefix():
    """**F-W1-01, demonstrated with the dataset's own ids.**"""
    assert len(SYNTHETIC_DOCTORS) == 14
    collisions = prefix_collisions(SYNTHETIC_DOCTORS)
    assert set(collisions) == {"SCN-DR"}
    assert len(collisions["SCN-DR"]) == 14
    # ...and the visible consequence: one identical string from many doctors.
    tokens = {token_for(doctor_id, 1) for doctor_id in SYNTHETIC_DOCTORS}
    assert tokens == {"T-SCN-DR-001"}


def test_a_per_doctor_prefix_removes_the_collision():
    settings = resolve_numbering({"doctor_prefixes": {
        doctor_id: f"DR{doctor_id[-3:]}" for doctor_id in SYNTHETIC_DOCTORS}})
    assert prefix_collisions(SYNTHETIC_DOCTORS, settings) == {}
    tokens = {token_for(doctor_id, 1, numbering_prefix(settings, doctor_id))
              for doctor_id in SYNTHETIC_DOCTORS}
    assert len(tokens) == 14
    assert "T-DR111-001" in tokens


def test_an_organization_wide_prefix_alone_cannot_remove_a_collision():
    """The reason ``doctor_prefixes`` exists at all — a fact, not a preference."""
    settings = resolve_numbering({"prefix": "SSG"})
    assert prefix_collisions(SYNTHETIC_DOCTORS, settings) == {
        "SSG": sorted(SYNTHETIC_DOCTORS)}


def test_a_doctor_override_beats_the_organization_prefix():
    settings = resolve_numbering({"prefix": "SSG",
                                  "doctor_prefixes": {"scn-dr-111": "SSG1"}})
    assert numbering_prefix(settings, "scn-dr-111") == "SSG1"
    assert numbering_prefix(settings, "scn-dr-112") == "SSG"


def test_prefixes_are_normalised_and_bounded():
    assert resolve_numbering({"prefix": " ssg-1 "})["prefix"] == "SSG-1"
    assert token_for("scn-dr-111", 1, "ssg-1") == "T-SSG-1-001"
    with pytest.raises(NumberingError):
        resolve_numbering({"prefix": "TOO-LONG-PREFIX"})
    with pytest.raises(NumberingError):
        resolve_numbering({"prefix": ""})
    with pytest.raises(NumberingError):
        resolve_numbering({"prefix": "A B"})
    with pytest.raises(NumberingError):
        resolve_numbering({"prefix": 7})


def test_the_serial_width_is_configurable_within_limits():
    assert token_for("scn-dr-111", 7, None, 4) == "T-SCN-DR-0007"
    assert token_for("scn-dr-111", 7, None, 1) == "T-SCN-DR-7"
    assert resolve_numbering({"serial_width": 4})["serial_width"] == 4
    for bad in (0, 7, "wide"):
        with pytest.raises(NumberingError):
            resolve_numbering({"serial_width": bad})


# ---------------------------------------------------------------------------
# The configuration surface is validated, never trusted
# ---------------------------------------------------------------------------

def test_no_configuration_means_todays_behaviour():
    assert resolve_numbering(None) == TOKEN_NUMBERING_DEFAULTS
    assert resolve_numbering({}) == TOKEN_NUMBERING_DEFAULTS


@pytest.mark.parametrize("config,message", [
    ({"mode": "weekly"}, "mode"),
    ({"scope": "branch"}, "scope"),
    ({"unknown_field": 1}, "unknown"),
    ("daily", "mapping"),
    ({"doctor_prefixes": {"scn-dr-111": "A", "scn-dr-112": "A"}}, "same prefix"),
    ({"doctor_prefixes": {"": "A"}}, "non-empty"),
])
def test_a_bad_configuration_is_refused_with_a_named_field(config, message):
    with pytest.raises(NumberingError) as error:
        resolve_numbering(config)
    assert message in str(error.value)


def test_a_known_but_unimplemented_mode_is_refused_by_the_allocator():
    """Continuous/room numbering are *known* values, and refused by name."""
    continuous = resolve_numbering({"mode": "continuous"})
    room = resolve_numbering({"scope": "room"})
    session = _sqlite_session()
    try:
        with pytest.raises(NumberingError, match="continuous"):
            allocate_daily_token(session, "scn-dr-111", DAY, numbering=continuous)
        with pytest.raises(NumberingError, match="room"):
            allocate_daily_token(session, "scn-dr-111", DAY, numbering=room)
    finally:
        session.close()


# ---------------------------------------------------------------------------
# The canonical allocator still allocates — on a real (SQLite) scratch database
# ---------------------------------------------------------------------------

def test_the_allocator_still_issues_a_daily_serial_per_doctor_and_day():
    session = _sqlite_session()
    try:
        first = allocate_daily_token(session, "scn-dr-111", DAY)
        second = allocate_daily_token(session, "scn-dr-111", DAY)
        other_doctor = allocate_daily_token(session, "scn-dr-112", DAY)
        next_day = allocate_daily_token(session, "scn-dr-111", DAY.replace(day=29))
        assert first == (1, "T-SCN-DR-001")
        assert second == (2, "T-SCN-DR-002")
        assert other_doctor == (1, "T-SCN-DR-001")     # F-W1-01 as it stands
        assert next_day == (1, "T-SCN-DR-001")
    finally:
        session.close()


def test_a_configured_prefix_flows_through_the_allocator():
    session = _sqlite_session()
    try:
        settings = resolve_numbering({"doctor_prefixes": {"scn-dr-111": "DR111"}})
        serial, token = allocate_daily_token(session, "scn-dr-111", DAY,
                                             numbering=settings)
        assert (serial, token) == (1, "T-DR111-001")
        # The sequence row is keyed by doctor+day, so the serial is unaffected by
        # the prefix: configuration changes the label, never the counter.
        assert session.execute(text(
            "SELECT last_value FROM queue_sequences "
            "WHERE doctor_id = :d AND date = :dt"),
            {"d": "scn-dr-111", "dt": DAY}).scalar() == 1
    finally:
        session.close()


# ---------------------------------------------------------------------------
# F-W1-03: the duplicate pre-check that precedes any UNIQUE constraint
# ---------------------------------------------------------------------------

def _queue_entry(entry_id, doctor_id, token):
    from common.models import QueueEntry
    return QueueEntry(
        id=entry_id, organization_id="scn-org-101", branch_id="scn-br-111",
        doctor_id=doctor_id, date=DAY, position=1, token=token,
        # ``patient_id`` is NOT NULL; SQLite does not enforce the foreign key
        # here, and this module is about tokens, not patient rows.
        patient_id="scn-pat-101-001",
        entry_source="walk_in", status="waiting")


def test_the_duplicate_pre_check_is_empty_on_a_clean_sequence():
    session = _sqlite_session()
    try:
        for _ in range(3):
            allocate_daily_token(session, "scn-dr-111", DAY)
        session.add(_queue_entry("scn-qe-1", "scn-dr-111", "T-SCN-DR-001"))
        session.add(_queue_entry("scn-qe-2", "scn-dr-111", "T-SCN-DR-002"))
        session.commit()
        assert duplicate_tokens(session) == []
    finally:
        session.close()


def test_the_duplicate_pre_check_finds_a_planted_duplicate():
    session = _sqlite_session()
    try:
        session.add(_queue_entry("scn-qe-1", "scn-dr-111", "T-SCN-DR-001"))
        session.add(_queue_entry("scn-qe-2", "scn-dr-111", "T-SCN-DR-001"))
        session.commit()
        found = duplicate_tokens(session)
        assert len(found) == 1
        assert found[0]["token"] == "T-SCN-DR-001"
        assert found[0]["count"] == 2
        assert found[0]["doctor_id"] == "scn-dr-111"
    finally:
        session.close()


def test_the_pre_check_is_scoped_per_doctor_and_day():
    """The same token string from two doctors is *not* a duplicate."""
    session = _sqlite_session()
    try:
        session.add(_queue_entry("scn-qe-1", "scn-dr-111", "T-SCN-DR-001"))
        session.add(_queue_entry("scn-qe-2", "scn-dr-112", "T-SCN-DR-001"))
        session.commit()
        assert duplicate_tokens(session) == []
    finally:
        session.close()


