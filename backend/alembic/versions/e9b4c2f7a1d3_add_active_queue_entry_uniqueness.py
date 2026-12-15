"""add_active_queue_entry_uniqueness

Revision ID: e9b4c2f7a1d3
Revises: c6f2a9d4e7b1
Create Date: 2026-12-15

VS-10 P10: one *active* queue entry per appointment, enforced by the database.
The partial unique index is forward-only and idempotent; terminal entries stay
as history, so the predicate covers only the live statuses.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'e9b4c2f7a1d3'
down_revision: Union[str, Sequence[str], None] = 'c6f2a9d4e7b1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "queue_entries"
INDEX = "uq_queue_active_appointment"
PREDICATE = sa.text(
    "appointment_id IS NOT NULL AND status IN "
    "('waiting','called','in_consultation','skipped')")


def upgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if not inspector.has_table(TABLE):
        return
    names = {i["name"] for i in inspector.get_indexes(TABLE)}
    if INDEX not in names:
        op.create_index(INDEX, TABLE, ["organization_id", "appointment_id"],
                        unique=True, postgresql_where=PREDICATE)


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table(TABLE):
        names = {i["name"] for i in inspector.get_indexes(TABLE)}
        if INDEX in names:
            op.drop_index(INDEX, table_name=TABLE)
