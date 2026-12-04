"""add_schedule_change_requests

Revision ID: d1a4c7e92b38
Revises: c9a2f4b8d1e7
Create Date: 2026-12-04

DR-WORK-04 — a doctor may ask for leave or for a change to their availability,
and an authorised administrator decides.  This revision adds the one table that
workflow needs and nothing else.

What is added
-------------
``schedule_change_requests`` — one row per filed request:

* the scope (``organization_id``, ``branch_id``, ``schedule_id``,
  ``doctor_id``), all taken from the schedule the request names;
* the request (``request_type``, ``start_date``/``end_date``, an optional
  ``start_time``/``end_time`` window, ``reason``);
* the lifecycle (``status`` plus ``requested_by``/``requested_at`` and
  ``decided_by``/``decided_at``/``decision_reason``);
* the consequence (``impact_snapshot`` and ``applied_block_id``).

Two check constraints and one partial unique index are part of the table, not a
convention:

``ck_request_dates_ordered``      ``end_date >= start_date``
``ck_request_window_pair``        ``(start_time IS NULL) = (end_time IS NULL)``
``uq_request_pending_duplicate``  one **pending** row per
                                  ``(schedule, type, dates, window)``

The duplicate index indexes the two time columns through ``coalesce`` because
PostgreSQL treats NULLs as distinct inside a unique index; without it two
whole-day duplicates would both be accepted.  It is partial on
``status = 'pending'`` because decided rows are allowed to repeat history.

What is deliberately **not** changed
------------------------------------
* ``schedule_blocks`` is not altered.  Approval writes an ordinary block
  through the existing rules, so the availability read and the booking guard
  need no change and cannot drift.
* No column is added to ``schedules``, ``schedule_sessions`` or
  ``appointments``.  Appointments are never cancelled, moved or rewritten by
  this feature (BR §13.7, BR §19.6) — the table records what the reviewer was
  shown, not a change to a booking.
* No backfill: there is nothing to backfill.  A request exists only once a
  doctor files one.
* No retention or deletion mechanism, and no ``ON DELETE CASCADE`` anywhere.  A
  decided request is history; ``applied_block_id`` uses the default NO ACTION
  because a block is never deleted either, and a cascade would silently permit
  the deletion this project forbids (``.clinerules`` §3).

Forward-only and idempotent
---------------------------
The table is created only when ``has_table`` says it is absent, and every index
is created with ``IF NOT EXISTS``, so a second ``alembic upgrade head`` against a
database that already has the new shape is a no-op.  No data is rewritten.

The downgrade refuses while any request exists
----------------------------------------------
Dropping the table would delete the record of who asked, who decided and why —
the audit trail's subject matter, not a cache.  ``downgrade`` therefore raises
before it touches the schema when a single row is present, and only drops an
**empty** table.  Resolving existing rows is a deliberate, reviewed act; it is
not a migration side effect.

Not applied here
----------------
This revision has **not** been run against any database.  ``.clinerules`` §13.5
and the work order both forbid pointing a schema change at ``amsdp`` or
``amsdp_demo`` without a separate, explicit Product Owner approval, and none was
requested for DR-WORK-04.  It is written, reviewed and left unapplied; the
implementation report says so in the same words.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'd1a4c7e92b38'
down_revision: Union[str, Sequence[str], None] = 'c9a2f4b8d1e7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = 'schedule_change_requests'

#: Every plain index the model declares, as ``(name, columns)``.  ``CREATE INDEX
#: IF NOT EXISTS`` is idempotent by itself, which is why the upgrade states them
#: as plain SQL rather than re-implementing a catalogue diff.
PLAIN_INDEXES = (
    ('idx_request_org', 'organization_id'),
    ('idx_request_branch_status', 'branch_id, status'),
    ('idx_request_schedule_status', 'schedule_id, status'),
    ('idx_request_doctor_start', 'doctor_id, start_date'),
)

CREATE_DUPLICATE_INDEX = (
    "CREATE UNIQUE INDEX IF NOT EXISTS uq_request_pending_duplicate "
    "ON " + TABLE + " (schedule_id, request_type, start_date, end_date, "
    "coalesce(start_time, ''), coalesce(end_time, '')) "
    "WHERE status = 'pending'"
)


def upgrade() -> None:
    """Create the request table and its indexes; never rewrites a row."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    if not inspector.has_table(TABLE):
        op.create_table(
            TABLE,
            sa.Column('id', sa.String(), primary_key=True),
            sa.Column('organization_id', sa.String(),
                      sa.ForeignKey('organizations.id'), nullable=False),
            sa.Column('branch_id', sa.String(),
                      sa.ForeignKey('branches.id'), nullable=False),
            sa.Column('schedule_id', sa.String(),
                      sa.ForeignKey('schedules.id'), nullable=False),
            sa.Column('doctor_id', sa.String(),
                      sa.ForeignKey('doctors.id'), nullable=False),
            sa.Column('request_type', sa.String(length=30), nullable=False),
            sa.Column('start_date', sa.Date(), nullable=False),
            sa.Column('end_date', sa.Date(), nullable=False),
            sa.Column('start_time', sa.String(length=5), nullable=True),
            sa.Column('end_time', sa.String(length=5), nullable=True),
            sa.Column('reason', sa.String(length=200), nullable=False),
            sa.Column('status', sa.String(length=20), nullable=False,
                      server_default='pending'),
            sa.Column('requested_by', sa.String(), nullable=False),
            sa.Column('requested_at', sa.DateTime(timezone=True),
                      server_default=sa.text('now()')),
            sa.Column('decided_by', sa.String(), nullable=True),
            sa.Column('decided_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('decision_reason', sa.String(length=200), nullable=True),
            sa.Column('applied_block_id', sa.String(),
                      sa.ForeignKey('schedule_blocks.id'), nullable=True),
            sa.Column('impact_snapshot', sa.JSON(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True),
                      server_default=sa.text('now()')),
            sa.Column('updated_at', sa.DateTime(timezone=True),
                      server_default=sa.text('now()')),
            sa.CheckConstraint('end_date >= start_date',
                               name='ck_request_dates_ordered'),
            sa.CheckConstraint('(start_time IS NULL) = (end_time IS NULL)',
                               name='ck_request_window_pair'),
        )

    for name, columns in PLAIN_INDEXES:
        op.execute(f"CREATE INDEX IF NOT EXISTS {name} ON {TABLE} ({columns})")
    op.execute(CREATE_DUPLICATE_INDEX)


def downgrade() -> None:
    """Drop an **empty** request table; refuse while it holds history.

    A decided request is the record of an audited decision, so the same rule the
    audit trail follows applies: it is not deleted to make a migration easier.
    """
    connection = op.get_bind()
    if not sa.inspect(connection).has_table(TABLE):
        return
    rows = connection.execute(
        sa.text("SELECT count(*) FROM " + TABLE)).scalar() or 0
    if rows:
        raise RuntimeError(
            f"refusing to downgrade DR-WORK-04: {TABLE} holds {rows} row(s) of "
            "filed and decided requests. Dropping the table would delete the "
            "record of who asked, who decided and why. Resolve those rows "
            "deliberately (a reviewed decision), then downgrade.")
    op.drop_table(TABLE)
