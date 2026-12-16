"""add_account_verification_challenges

Revision ID: f4b2d8e6a1c9
Revises: d7c1e9f4a2b6
Create Date: 2026-12-16

VS-12 / architecture V1.3.2 §I.3: one verification challenge table for both
planes.  Forward-only and idempotent: one new table with its checks and its
partial unique index; no existing row is read or rewritten.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'f4b2d8e6a1c9'
down_revision: Union[str, Sequence[str], None] = 'd7c1e9f4a2b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "account_verification_challenges"
LIVE_INDEX = "uq_challenge_live_owner"
ORG_INDEX = "idx_challenge_org"


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table(TABLE):
        op.create_table(
            TABLE,
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("owner_kind", sa.String(16), nullable=False),
            sa.Column("staff_user_id", sa.String(),
                      sa.ForeignKey("staff_users.id"), nullable=True),
            sa.Column("patient_account_id", sa.String(),
                      sa.ForeignKey("patient_accounts.id"), nullable=True),
            sa.Column("organization_id", sa.String(),
                      sa.ForeignKey("organizations.id"), nullable=True),
            sa.Column("purpose", sa.String(32), nullable=False,
                      server_default=sa.text("'registration'")),
            sa.Column("channel", sa.String(20), nullable=False),
            sa.Column("destination_masked", sa.String(64), nullable=False),
            sa.Column("destination_hash", sa.String(64), nullable=False),
            sa.Column("code_hash", sa.String(64), nullable=False),
            sa.Column("code_salt", sa.String(32), nullable=False),
            sa.Column("attempts", sa.Integer(), nullable=False,
                      server_default=sa.text("0")),
            sa.Column("max_attempts", sa.Integer(), nullable=False,
                      server_default=sa.text("5")),
            sa.Column("sent_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("superseded_at", sa.DateTime(timezone=True), nullable=True),
            sa.CheckConstraint(
                "(owner_kind = 'staff' AND staff_user_id IS NOT NULL "
                "AND patient_account_id IS NULL) OR "
                "(owner_kind = 'patient' AND patient_account_id IS NOT NULL "
                "AND staff_user_id IS NULL)",
                name="ck_challenge_one_owner"),
            sa.CheckConstraint("attempts >= 0 AND max_attempts >= 1",
                               name="ck_challenge_attempts"),
        )
    # One live challenge per (owner namespace, owner, purpose).  The expression
    # index is created with raw DDL so it is idempotent and exact.
    op.execute(sa.text(
        f"CREATE UNIQUE INDEX IF NOT EXISTS {LIVE_INDEX} ON {TABLE} "
        "(owner_kind, COALESCE(staff_user_id, patient_account_id), purpose) "
        "WHERE consumed_at IS NULL AND superseded_at IS NULL"))
    indexes = {i["name"] for i in inspector.get_indexes(TABLE)}
    if ORG_INDEX not in indexes:
        op.create_index(ORG_INDEX, TABLE, ["organization_id"])


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table(TABLE):
        op.execute(sa.text(f"DROP INDEX IF EXISTS {LIVE_INDEX}"))
        op.drop_table(TABLE)
