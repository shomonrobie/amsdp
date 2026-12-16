"""add_platform_support_grants

Revision ID: d7c1e9f4a2b6
Revises: e9b4c2f7a1d3
Create Date: 2026-12-15

VS-11 / architecture §K.2: a tenant-consented, time-boxed platform support
entry.  Forward-only and idempotent: one new table with its checks and indexes;
no existing row is read or rewritten.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'd7c1e9f4a2b6'
down_revision: Union[str, Sequence[str], None] = 'e9b4c2f7a1d3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "platform_support_grants"


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table(TABLE):
        op.create_table(
            TABLE,
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("organization_id", sa.String(),
                      sa.ForeignKey("organizations.id"), nullable=False),
            sa.Column("module", sa.String(50), nullable=False),
            sa.Column("purpose", sa.String(200), nullable=False),
            sa.Column("status", sa.String(20), nullable=False,
                      server_default=sa.text("'pending_consent'")),
            sa.Column("requested_by", sa.String(), nullable=False),
            sa.Column("requested_by_role", sa.String(30), nullable=False),
            sa.Column("requested_at", sa.DateTime(timezone=True),
                      server_default=sa.text("now()")),
            sa.Column("proposed_minutes", sa.Integer(), nullable=False),
            sa.Column("consented_by", sa.String()),
            sa.Column("consented_by_role", sa.String(30)),
            sa.Column("consented_at", sa.DateTime(timezone=True)),
            sa.Column("expires_at", sa.DateTime(timezone=True)),
            sa.Column("revoked_by", sa.String()),
            sa.Column("revoked_at", sa.DateTime(timezone=True)),
            sa.Column("ended_at", sa.DateTime(timezone=True)),
            sa.Column("ended_reason", sa.String(100),
                      server_default=sa.text("''")),
            sa.Column("created_at", sa.DateTime(timezone=True),
                      server_default=sa.text("now()")),
            sa.CheckConstraint(
                "status IN ('pending_consent','active','revoked','expired')",
                name="ck_support_grant_status"),
            sa.CheckConstraint(
                "proposed_minutes >= 1 AND proposed_minutes <= 60",
                name="ck_support_grant_minutes"),
        )
    indexes = {i["name"] for i in inspector.get_indexes(TABLE)}
    if "idx_support_grant_org_status" not in indexes:
        op.create_index("idx_support_grant_org_status", TABLE,
                        ["organization_id", "status"])
    if "idx_support_grant_expiry" not in indexes:
        op.create_index("idx_support_grant_expiry", TABLE, ["expires_at"])


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table(TABLE):
        op.drop_table(TABLE)
