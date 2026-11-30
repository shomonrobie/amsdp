"""add_queue_entry_priority

Revision ID: f2c8d1a4b907
Revises: e1b7c4a9d236
Create Date: 2026-11-28

MP-09 / BR §28 — facility-authorised priority on a queue entry.

Five **additive** columns on ``queue_entries``, and nothing else:

``priority_level``
    ``0`` (none) or ``1`` (priority), ``NOT NULL DEFAULT 0``.  Deliberately not a
    scale: BR §28.5 says AMSDP does not assess or triage clinical urgency, so a
    numeric ladder is not offered.  The server default is what makes this
    migration safe for rows that already exist — every historical entry is
    "not priority", which is the truthful reading.
``priority_reason``
    the bounded reason the assigning actor recorded (BR §28.4's audit input,
    kept on the row so the queue view can show *why* without a join).
``priority_set_at`` / ``priority_set_by``
    when and by whom the flag last changed.  Both survive removal, so an entry
    that was prioritised and then cleared still says when it happened.
``priority_history``
    append-only JSON list of ``{action, level, reason, actor, at, position}``,
    the same shape and purpose as the existing ``status_history`` /
    ``position_history`` columns.

Deliberately unchanged
----------------------
No existing column, constraint or index is touched, and **no row is reordered**.
Position remains the only ordering authority: the ``front_of_queue`` policy moves
a row through the ordinary position path (``position_history`` + one
``queue.reposition`` audit event per moved row) at request time, never here.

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
revision: str = 'f2c8d1a4b907'
down_revision: Union[str, Sequence[str], None] = 'e1b7c4a9d236'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = 'queue_entries'

#: column name -> zero-argument callable returning a fresh ``sa.Column``.
#: Built lazily because a ``Column`` object may only be attached once.
COLUMNS = (
    ('priority_level',
     lambda: sa.Column('priority_level', sa.Integer(), nullable=False,
                       server_default='0')),
    ('priority_reason',
     lambda: sa.Column('priority_reason', sa.String(length=200),
                       nullable=True)),
    ('priority_set_at',
     lambda: sa.Column('priority_set_at', sa.DateTime(timezone=True),
                       nullable=True)),
    ('priority_set_by',
     lambda: sa.Column('priority_set_by', sa.String(), nullable=True)),
    ('priority_history',
     lambda: sa.Column('priority_history', sa.JSON(), nullable=True)),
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

    Dropping these columns drops the *stored* priority flag with them.  The
    append-only audit trail in ``audit_events`` is untouched — it is the record
    of who assigned or removed priority, and it is deliberately not a schema
    artefact that a downgrade may rewrite (BR §40, AMSDP rule 3).
    """
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if not inspector.has_table(TABLE):
        return
    existing = {column['name'] for column in inspector.get_columns(TABLE)}
    for name, _ in reversed(COLUMNS):
        if name in existing:
            op.drop_column(TABLE, name)
