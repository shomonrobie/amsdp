"""Wave 2 (W2.2) — seat allocation and capacity release, on a scratch database.

W2.2 asks that *"cancelled appointments release capacity only according to
existing approved rules"*.  The rule is implemented by
``common.capacity``: an appointment **claims a numbered seat** in its slot and a
status transition that frees the seat calls :func:`common.capacity.release_seat`.
This module exercises that module directly against an in-memory SQLite scratch
database built from the product's own metadata, so the contract is tested for
real — not asserted by reading the code.

What it cannot prove: that every service path calls ``release_seat`` (that is
what the database-backed appointment/queuing suites assert), and that a
PostgreSQL ``UNIQUE`` constraint — not the application count — wins a genuine
race between two connections.  SQLite enforces the same unique constraint, so the
insert path is real, but a two-connection race needs two connections and a
server; recorded as unproven in the Wave 2 report.
"""

from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import common.models                                             # noqa: F401
from common.capacity import SlotFull, claim_seat, release_seat, seat_of
from common.database import Base

DAY = date(2026, 11, 28)
DOCTOR = "scn-dr-111"
OTHER_DOCTOR = "scn-dr-112"
SLOT = "19:00"                      # the evening shift (BR §31)


def _create_sqlite_schema(engine):
    """The product schema, with PostgreSQL-only partial indexes degraded.

    Same limitation as the writer harness: SQLite emits a
    ``postgresql_where`` unique index as a plain UNIQUE index.  Only the DDL is
    affected; the unique constraints this module exercises
    (``uq_slot_allocation``) are ordinary ones and are enforced exactly.
    """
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
    session = Session(engine)
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def _claim(session, appointment_id, *, doctor_id=DOCTOR, capacity=1,
           slot_key=SLOT, day=DAY):
    return claim_seat(session, organization_id="scn-org-101", doctor_id=doctor_id,
                      appointment_date=day, slot_key=slot_key,
                      appointment_id=appointment_id, capacity=capacity,
                      slot_end="19:15")


def test_seats_are_taken_lowest_first_and_are_not_skipped(session):
    assert _claim(session, "scn-appt-a", capacity=3) == 1
    assert _claim(session, "scn-appt-b", capacity=3) == 2
    assert _claim(session, "scn-appt-c", capacity=3) == 3
    assert seat_of(session, "scn-appt-c").seat_number == 3


def test_a_full_slot_refuses_the_next_claim(session):
    _claim(session, "scn-appt-a")
    with pytest.raises(SlotFull):
        _claim(session, "scn-appt-b")
    assert seat_of(session, "scn-appt-b") is None


def test_a_released_seat_becomes_sellable_again(session):
    """The capacity-release rule, in one assertion."""
    _claim(session, "scn-appt-a")
    with pytest.raises(SlotFull):
        _claim(session, "scn-appt-b")
    assert release_seat(session, "scn-appt-a") is True
    assert seat_of(session, "scn-appt-a") is None
    # The same seat is re-sold, and the released appointment holds nothing.
    assert _claim(session, "scn-appt-b") == 1
    assert release_seat(session, "scn-appt-a") is False


def test_a_losing_claim_does_not_poison_the_transaction(session):
    """The SAVEPOINT is the reason a 422 can be answered cleanly."""
    _claim(session, "scn-appt-a")
    with pytest.raises(SlotFull):
        _claim(session, "scn-appt-b")
    # The session still works: the refusal rolled back only the claim.
    assert release_seat(session, "scn-appt-a") is True
    session.commit()
    assert _claim(session, "scn-appt-b") == 1
    session.commit()
    assert seat_of(session, "scn-appt-b").seat_number == 1


def test_seat_numbering_is_per_doctor_per_day_per_slot(session):
    assert _claim(session, "scn-appt-a") == 1
    assert _claim(session, "scn-appt-b", doctor_id=OTHER_DOCTOR) == 1
    assert _claim(session, "scn-appt-c", slot_key="20:00") == 1
    assert _claim(session, "scn-appt-d",
                  day=DAY.replace(day=29)) == 1


def test_the_slot_window_is_stored_with_the_seat(session):
    _claim(session, "scn-appt-a")
    row = seat_of(session, "scn-appt-a")
    assert row.slot_key == SLOT
    assert row.slot_end == "19:15"
    assert row.kind == "scheduled"
    assert row.organization_id == "scn-org-101"


def test_a_zero_capacity_still_sells_one_seat(session):
    """``capacity=0`` is a caller mistake, not a way to close a slot."""
    assert _claim(session, "scn-appt-a", capacity=0) == 1
    with pytest.raises(SlotFull):
        _claim(session, "scn-appt-b", capacity=0)
