"""add_onboarding_requests_and_staff_memberships

Revision ID: b7f3c1a90d24
Revises: d1a4c7e92b38
Create Date: 2026-12-13

VS-03 — self-service organisation onboarding with idempotent, replay-safe
provisioning.

Two tables, both new; nothing existing is altered and no row is rewritten:

* ``onboarding_requests`` — the idempotency record (key, payload hash, outcome
  and the identifiers provisioning produced).
* ``staff_memberships`` — the person↔organisation membership, with the
  ``POB-21`` one-managed-organisation rule expressed as a **partial unique
  index** over ``staff_user_id`` for live managed memberships.

Forward-only and idempotent: every object is created only when it is absent, so
re-running this revision on a database that already has it is a no-op rather
than an error.  ``downgrade()`` drops exactly what ``upgrade()`` created.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'b7f3c1a90d24'
down_revision: Union[str, Sequence[str], None] = 'd1a4c7e92b38'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema (idempotent)."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    if not inspector.has_table('onboarding_requests'):
        op.create_table(
            'onboarding_requests',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('idempotency_key', sa.String(length=120), nullable=False),
            sa.Column('payload_hash', sa.String(length=64), nullable=False),
            sa.Column('outcome', sa.String(length=20), nullable=False,
                      server_default='provisioned'),
            sa.Column('organization_id', sa.String(), nullable=True),
            sa.Column('first_branch_id', sa.String(), nullable=True),
            sa.Column('admin_staff_user_id', sa.String(), nullable=True),
            sa.Column('response', sa.JSON(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
            sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
            sa.ForeignKeyConstraint(['first_branch_id'], ['branches.id'], ),
            sa.ForeignKeyConstraint(['admin_staff_user_id'], ['staff_users.id'], ),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('idempotency_key',
                                name='uq_onboarding_idempotency_key'),
        )
        op.create_index('idx_onboarding_created', 'onboarding_requests',
                        ['created_at'])

    if not inspector.has_table('staff_memberships'):
        op.create_table(
            'staff_memberships',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('staff_user_id', sa.String(), nullable=False),
            sa.Column('organization_id', sa.String(), nullable=False),
            sa.Column('branch_id', sa.String(), nullable=True),
            sa.Column('role', sa.String(length=30), nullable=False),
            sa.Column('managed', sa.Boolean(), nullable=False,
                      server_default=sa.text('false')),
            sa.Column('status', sa.String(length=20), nullable=False,
                      server_default='active'),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('withdrawn_at', sa.DateTime(timezone=True), nullable=True),
            sa.ForeignKeyConstraint(['branch_id'], ['branches.id'], ),
            sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
            sa.ForeignKeyConstraint(['staff_user_id'], ['staff_users.id'], ),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('staff_user_id', 'organization_id',
                                name='uq_staff_membership_person_org'),
        )
        op.create_index('idx_staff_membership_org', 'staff_memberships',
                        ['organization_id'])
        op.create_index('idx_staff_membership_staff', 'staff_memberships',
                        ['staff_user_id'])

    # POB-21 — one live managed organisation per person.  Written as raw SQL so
    # the partial predicate is explicit, and with IF NOT EXISTS so a re-run is a
    # no-op.  A suspended membership still occupies the slot: only withdrawal
    # (withdrawn_at) frees it.
    op.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS uq_staff_managed_membership "
        "ON staff_memberships (staff_user_id) "
        "WHERE managed IS TRUE AND withdrawn_at IS NULL"
    )


def downgrade() -> None:
    """Downgrade schema."""
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    if inspector.has_table('staff_memberships'):
        op.execute("DROP INDEX IF EXISTS uq_staff_managed_membership")
        op.drop_index('idx_staff_membership_staff',
                      table_name='staff_memberships')
        op.drop_index('idx_staff_membership_org', table_name='staff_memberships')
        op.drop_table('staff_memberships')

    if inspector.has_table('onboarding_requests'):
        op.drop_index('idx_onboarding_created', table_name='onboarding_requests')
        op.drop_table('onboarding_requests')
