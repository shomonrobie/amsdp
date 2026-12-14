"""add_staff_invitations_and_role_assignments

Revision ID: c4e7a1b93f28
Revises: b7f3c1a90d24
Create Date: 2026-12-13

VS-04 — staff, invitations, memberships and effective-dated scoped roles with
history.  Three new tables; nothing existing is altered and no row is rewritten:

* ``staff_invitations`` — the invitation record and the SHA-256 of its one-time
  token (the raw token is never stored).
* ``staff_role_assignments`` — the effective-dated state machine, with the
  one-operational-role rule as the **partial unique index**
  ``uq_staff_one_operational_role`` over ``(staff_user_id, organization_id)``
  where ``occupies_slot`` is true.
* ``staff_role_assignment_history`` — the append-only record of every transition.

Forward-only and idempotent: every object is created only when it is absent.
``downgrade()`` drops exactly what ``upgrade()`` created.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'c4e7a1b93f28'
down_revision: Union[str, Sequence[str], None] = 'b7f3c1a90d24'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema (idempotent)."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    if not inspector.has_table('staff_invitations'):
        op.create_table(
            'staff_invitations',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('organization_id', sa.String(), nullable=False),
            sa.Column('branch_id', sa.String(), nullable=True),
            sa.Column('username', sa.String(length=100), nullable=False),
            sa.Column('display_name', sa.String(length=200), nullable=False),
            sa.Column('role', sa.String(length=30), nullable=False),
            sa.Column('mobile', sa.String(length=30), nullable=True),
            sa.Column('email', sa.String(length=200), nullable=True),
            sa.Column('locale', sa.String(length=10), nullable=True),
            sa.Column('token_hash', sa.String(length=64), nullable=False),
            sa.Column('status', sa.String(length=20), nullable=False,
                      server_default='pending'),
            sa.Column('invited_by', sa.String(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
            sa.Column('accepted_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('accepted_staff_user_id', sa.String(), nullable=True),
            sa.Column('delivery_status', sa.String(length=30), nullable=False,
                      server_default='channel_unavailable'),
            sa.ForeignKeyConstraint(['branch_id'], ['branches.id'], ),
            sa.ForeignKeyConstraint(['accepted_staff_user_id'], ['staff_users.id'], ),
            sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('token_hash', name='uq_staff_invitation_token'),
            sa.UniqueConstraint('organization_id', 'username',
                                name='uq_staff_invitation_org_username'),
        )
        op.create_index('idx_staff_invitation_org', 'staff_invitations',
                        ['organization_id'])
        op.create_index('idx_staff_invitation_status', 'staff_invitations',
                        ['status'])

    if not inspector.has_table('staff_role_assignments'):
        op.create_table(
            'staff_role_assignments',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('staff_user_id', sa.String(), nullable=False),
            sa.Column('organization_id', sa.String(), nullable=False),
            sa.Column('branch_id', sa.String(), nullable=True),
            sa.Column('scope_type', sa.String(length=20), nullable=False,
                      server_default='organization'),
            sa.Column('doctor_id', sa.String(), nullable=True),
            sa.Column('role', sa.String(length=30), nullable=False),
            sa.Column('effective_from', sa.DateTime(timezone=True), nullable=False),
            sa.Column('effective_to', sa.DateTime(timezone=True), nullable=True),
            sa.Column('status', sa.String(length=20), nullable=False,
                      server_default='scheduled'),
            sa.Column('occupies_slot', sa.Boolean(), nullable=False,
                      server_default=sa.text('false')),
            sa.Column('superseded_by', sa.String(), nullable=True),
            sa.Column('created_by', sa.String(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('reason', sa.String(length=200), nullable=True),
            sa.CheckConstraint('effective_to IS NULL OR effective_to > effective_from',
                               name='ck_staff_assignment_window'),
            sa.ForeignKeyConstraint(['branch_id'], ['branches.id'], ),
            sa.ForeignKeyConstraint(['doctor_id'], ['doctors.id'], ),
            sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
            sa.ForeignKeyConstraint(['staff_user_id'], ['staff_users.id'], ),
            sa.PrimaryKeyConstraint('id'),
        )
        op.create_index('idx_staff_assignment_staff', 'staff_role_assignments',
                        ['staff_user_id'])
        op.create_index('idx_staff_assignment_org', 'staff_role_assignments',
                        ['organization_id'])
        op.create_index('idx_staff_assignment_due', 'staff_role_assignments',
                        ['status', 'effective_from'])

    # The one-operational-role rule.  Raw SQL so the partial predicate is
    # explicit, and IF NOT EXISTS so a re-run is a no-op.
    op.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS uq_staff_one_operational_role "
        "ON staff_role_assignments (staff_user_id, organization_id) "
        "WHERE occupies_slot IS TRUE"
    )

    if not inspector.has_table('staff_role_assignment_history'):
        op.create_table(
            'staff_role_assignment_history',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('assignment_id', sa.String(), nullable=False),
            sa.Column('staff_user_id', sa.String(), nullable=False),
            sa.Column('organization_id', sa.String(), nullable=False),
            sa.Column('branch_id', sa.String(), nullable=True),
            sa.Column('role', sa.String(length=30), nullable=False),
            sa.Column('action', sa.String(length=20), nullable=False),
            sa.Column('effective_from', sa.DateTime(timezone=True), nullable=False),
            sa.Column('effective_to', sa.DateTime(timezone=True), nullable=True),
            sa.Column('actor_id', sa.String(), nullable=True),
            sa.Column('reason', sa.String(length=200), nullable=True),
            sa.Column('recorded_at', sa.DateTime(timezone=True), nullable=True),
            sa.ForeignKeyConstraint(['assignment_id'], ['staff_role_assignments.id'], ),
            sa.ForeignKeyConstraint(['branch_id'], ['branches.id'], ),
            sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
            sa.ForeignKeyConstraint(['staff_user_id'], ['staff_users.id'], ),
            sa.PrimaryKeyConstraint('id'),
        )
        op.create_index('idx_staff_assignment_history_assignment',
                        'staff_role_assignment_history', ['assignment_id'])
        op.create_index('idx_staff_assignment_history_staff',
                        'staff_role_assignment_history', ['staff_user_id'])


def downgrade() -> None:
    """Downgrade schema."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    if inspector.has_table('staff_role_assignment_history'):
        op.drop_index('idx_staff_assignment_history_staff',
                      table_name='staff_role_assignment_history')
        op.drop_index('idx_staff_assignment_history_assignment',
                      table_name='staff_role_assignment_history')
        op.drop_table('staff_role_assignment_history')

    if inspector.has_table('staff_role_assignments'):
        op.execute("DROP INDEX IF EXISTS uq_staff_one_operational_role")
        op.drop_index('idx_staff_assignment_due',
                      table_name='staff_role_assignments')
        op.drop_index('idx_staff_assignment_org',
                      table_name='staff_role_assignments')
        op.drop_index('idx_staff_assignment_staff',
                      table_name='staff_role_assignments')
        op.drop_table('staff_role_assignments')

    if inspector.has_table('staff_invitations'):
        op.drop_index('idx_staff_invitation_status', table_name='staff_invitations')
        op.drop_index('idx_staff_invitation_org', table_name='staff_invitations')
        op.drop_table('staff_invitations')
