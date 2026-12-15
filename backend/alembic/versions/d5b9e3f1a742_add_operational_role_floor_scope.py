"""add_operational_role_floor_scope

Revision ID: d5b9e3f1a742
Revises: c4e7a1b93f28
Create Date: 2026-12-15

VS-05 — operational role surfaces (`POB-06`…`POB-08`, Architecture V1.3.3 §F.4).
Additive only: three nullable columns and their foreign keys, nothing existing
is altered and no row is rewritten.

* ``staff_role_assignments.floor_id`` — the floor a ``floor_assistant`` /
  ``doctor_assistant`` tenure is confined to (must belong to the assignment's
  branch).  Nullable: a floor is optional for every other role.
* ``staff_invitations.floor_id`` / ``staff_invitations.doctor_id`` — the scope
  the first assignment will carry when the invitation is accepted.

The schema change is **not** the `M-12` role-value mapping: no existing
``assistant`` row is re-mapped, renamed or removed here (that data act is
`Q-C` / `B-9`, still awaiting its own Product Owner decision).

Forward-only and idempotent: each column and constraint is created only when
absent.  ``downgrade()`` drops exactly what ``upgrade()`` created.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'd5b9e3f1a742'
down_revision: Union[str, Sequence[str], None] = 'c4e7a1b93f28'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

#: (table, column, foreign-key name, referent table)
COLUMNS = (
    ('staff_role_assignments', 'floor_id',
     'fk_staff_role_assignments_floor', 'facility_floors'),
    ('staff_invitations', 'floor_id',
     'fk_staff_invitations_floor', 'facility_floors'),
    ('staff_invitations', 'doctor_id',
     'fk_staff_invitations_doctor', 'doctors'),
)


def upgrade() -> None:
    """Upgrade schema (idempotent)."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    for table, column, fk_name, target in COLUMNS:
        if not inspector.has_table(table):
            continue
        existing_columns = {c['name'] for c in inspector.get_columns(table)}
        if column not in existing_columns:
            op.add_column(table, sa.Column(column, sa.String(), nullable=True))
        existing_fks = {fk['name'] for fk in inspector.get_foreign_keys(table)}
        if fk_name not in existing_fks:
            op.create_foreign_key(fk_name, table, target, [column], ['id'])


def downgrade() -> None:
    """Downgrade schema — drops exactly what upgrade() created."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    for table, column, fk_name, _target in reversed(COLUMNS):
        if not inspector.has_table(table):
            continue
        existing_fks = {fk['name'] for fk in inspector.get_foreign_keys(table)}
        if fk_name in existing_fks:
            op.drop_constraint(fk_name, table, type_='foreignkey')
        existing_columns = {c['name'] for c in inspector.get_columns(table)}
        if column in existing_columns:
            op.drop_column(table, column)
