"""add_appointment_hold_expires_at

Revision ID: a3f7c1d9e5b2
Revises: d5b9e3f1a742
Create Date: 2026-12-15

VS-07 — doctor availability, schedules, slots and double-booking prevention.

One additive, nullable column and one index, nothing else:

* ``appointments.hold_expires_at`` — the instant a booking hold (an appointment
  in ``AWAITING_CONFIRMATION``) lapses.  Null for every appointment that is not
  a hold, so existing rows and existing behaviour are untouched.
* ``idx_appt_hold_expiry`` on ``(status, hold_expires_at)`` — the shape the
  expiry sweep and the availability guard read.

Forward-only and idempotent: the column and the index are created only when
absent.  ``downgrade()`` drops exactly what ``upgrade()`` created.  No row is
rewritten and no default is backfilled (a missing value means "no hold").
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'a3f7c1d9e5b2'
down_revision: Union[str, Sequence[str], None] = 'd5b9e3f1a742'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "appointments"
COLUMN = "hold_expires_at"
INDEX = "idx_appt_hold_expiry"


def upgrade() -> None:
    """Upgrade schema (idempotent)."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if not inspector.has_table(TABLE):
        return
    existing_columns = {c['name'] for c in inspector.get_columns(TABLE)}
    if COLUMN not in existing_columns:
        op.add_column(TABLE, sa.Column(COLUMN, sa.DateTime(timezone=True),
                                       nullable=True))
    existing_indexes = {i['name'] for i in inspector.get_indexes(TABLE)}
    if INDEX not in existing_indexes:
        op.create_index(INDEX, TABLE, ["status", COLUMN])


def downgrade() -> None:
    """Downgrade schema — drops exactly what upgrade() created."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if not inspector.has_table(TABLE):
        return
    existing_indexes = {i['name'] for i in inspector.get_indexes(TABLE)}
    if INDEX in existing_indexes:
        op.drop_index(INDEX, table_name=TABLE)
    existing_columns = {c['name'] for c in inspector.get_columns(TABLE)}
    if COLUMN in existing_columns:
        op.drop_column(TABLE, COLUMN)
