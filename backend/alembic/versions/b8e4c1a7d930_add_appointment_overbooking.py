"""add_appointment_overbooking

Revision ID: b8e4c1a7d930
Revises: f2c8d1a4b907
Create Date: 2026-11-28

MP-13 / BR §22 — controlled appointment overbooking.

Two **additive** columns on ``appointments``, and nothing else:

``is_overbook``
    ``NOT NULL DEFAULT false``.  BR §22.6 requires normal capacity to be
    distinguishable from *additional* capacity.  A seat number above the
    published capacity shows that a seat was surplus; it does not show that the
    surplus was authorised.  This flag does.  The server default is what makes the
    migration safe: every existing appointment was booked under normal capacity,
    which is the truthful reading.
``overbook_reason``
    the bounded reason the authorising actor recorded (BR §22.5's audit input,
    kept on the row so a report can say *why* without a join).

Deliberately unchanged
----------------------
* **No capacity constraint is relaxed.**  ``slot_allocations`` keeps its
  ``UNIQUE (doctor_id, appointment_date, slot_key, seat_number)`` guarantee; an
  authorised allowance simply lets seat numbers run past the published capacity,
  so two concurrent requests still cannot claim the same seat (BR §22.7, §23.7).
* No existing column, constraint or index is touched, and no row is rewritten: an
  overbooking is an act performed at request time against an explicit,
  administrator-configured allowance, never a migration side effect.

Forward-only and idempotent: each column is added only when absent, so a second
``upgrade head`` on the same database is a no-op.

Not applied here to any deployment database.  This revision was authored in an
environment whose PostgreSQL (B-5) is unavailable, so it has **not** been run
against a live database; it must be applied by the approved deployment process
(``alembic current`` first, ``_tools/pg_backup.sh`` before any upgrade).
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'b8e4c1a7d930'
down_revision: Union[str, Sequence[str], None] = 'f2c8d1a4b907'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = 'appointments'

#: column name -> zero-argument callable returning a fresh ``sa.Column``.
#: Built lazily because a ``Column`` object may only be attached once.
COLUMNS = (
    ('is_overbook',
     lambda: sa.Column('is_overbook', sa.Boolean(), nullable=False,
                       server_default=sa.text('false'))),
    ('overbook_reason',
     lambda: sa.Column('overbook_reason', sa.String(length=200), nullable=True)),
)


def upgrade() -> None:
    """Upgrade schema."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if not inspector.has_table(TABLE):
        return
    existing = {column['name'] for column in inspector.get_columns(TABLE)}
    for name, factory in COLUMNS:
        if name not in existing:
            op.add_column(TABLE, factory())


def downgrade() -> None:
    """Downgrade schema.

    Dropping these columns drops the *stored* overbooking marker with them.  The
    append-only ``audit_events`` trail is untouched — that is the record of who
    exceeded capacity, why, and against which allowance (BR §22.5, §40), and it is
    deliberately not a schema artefact a downgrade may rewrite.
    """
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if not inspector.has_table(TABLE):
        return
    existing = {column['name'] for column in inspector.get_columns(TABLE)}
    for name, _ in reversed(COLUMNS):
        if name in existing:
            op.drop_column(TABLE, name)
