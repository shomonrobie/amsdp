"""add_patient_accounts

Revision ID: c6f2a9d4e7b1
Revises: a3f7c1d9e5b2
Create Date: 2026-12-15

VS-08 / architecture V1.3.3 §I.7.2-§I.7.3 (M-13), forward-only and idempotent:
organizations.patient_self_service_enabled (boolean NOT NULL DEFAULT false),
unique index patients (organization_id, id), patient_accounts with its
composite FK, partial unique index and three CHECK constraints.  No patient row
is read or rewritten.  The account_verification_challenges FK is added only if
that future table already exists.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'c6f2a9d4e7b1'
down_revision: Union[str, Sequence[str], None] = 'a3f7c1d9e5b2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ACCOUNTS = "patient_accounts"
ORG_SETTING = "patient_self_service_enabled"
PATIENT_INDEX = "uq_patients_org_id"
CHALLENGES = "account_verification_challenges"
CHALLENGE_FK = "fk_challenges_patient_account"


def _has_constraint(connection, table_name, name, kind):
    return connection.execute(sa.text(
        "select 1 from pg_constraint c join pg_class t on t.oid = c.conrelid "
        "where c.conname = :n and t.relname = :t and c.contype = :k"
    ), {"n": name, "t": table_name, "k": kind}).first() is not None


def upgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    if inspector.has_table("organizations"):
        if ORG_SETTING not in {c["name"] for c in
                               inspector.get_columns("organizations")}:
            op.add_column("organizations", sa.Column(
                ORG_SETTING, sa.Boolean(), nullable=False,
                server_default=sa.text("false")))

    if inspector.has_table("patients"):
        if PATIENT_INDEX not in {i["name"] for i in
                                 inspector.get_indexes("patients")}:
            op.create_index(PATIENT_INDEX, "patients",
                            ["organization_id", "id"], unique=True)

    if not inspector.has_table(ACCOUNTS):
        op.create_table(
            ACCOUNTS,
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("organization_id", sa.String(),
                      sa.ForeignKey("organizations.id"), nullable=False),
            sa.Column("patient_id", sa.String(), nullable=True),
            sa.Column("identifier_kind", sa.String(20), nullable=False,
                      server_default=sa.text("'mobile'")),
            sa.Column("identifier_normalised", sa.String(40), nullable=False),
            sa.Column("password_hash", sa.Text(), nullable=False),
            sa.Column("contact_verified_at", sa.DateTime(timezone=True)),
            sa.Column("patient_link_confirmed_at", sa.DateTime(timezone=True)),
            sa.Column("patient_link_source", sa.String(40)),
            sa.Column("status", sa.String(32), nullable=False,
                      server_default=sa.text("'pending_verification'")),
            sa.Column("token_version", sa.Integer(), nullable=False,
                      server_default=sa.text("1")),
            sa.Column("created_at", sa.DateTime(timezone=True),
                      server_default=sa.text("now()")),
            sa.Column("last_login_at", sa.DateTime(timezone=True)),
            sa.Column("disabled_at", sa.DateTime(timezone=True)),
            sa.Column("disabled_by", sa.String()),
            sa.Column("last_link_attempt_at", sa.DateTime(timezone=True)),
            sa.ForeignKeyConstraint(
                ["organization_id", "patient_id"],
                ["patients.organization_id", "patients.id"],
                name="fk_patient_accounts_org_patient", ondelete="RESTRICT"),
            sa.CheckConstraint("identifier_kind = 'mobile'",
                               name="ck_patient_identifier_kind"),
            sa.CheckConstraint(
                "(patient_id IS NULL AND patient_link_confirmed_at IS NULL "
                "AND patient_link_source IS NULL) OR (patient_id IS NOT NULL "
                "AND patient_link_confirmed_at IS NOT NULL "
                "AND patient_link_source IS NOT NULL)",
                name="ck_patient_link_facts_together"),
            sa.CheckConstraint(
                "status <> 'active' OR (contact_verified_at IS NOT NULL "
                "AND patient_id IS NOT NULL "
                "AND patient_link_confirmed_at IS NOT NULL)",
                name="ck_patient_active_requires_link"),
            sa.CheckConstraint(
                "status IN ('pending_verification','pending_patient_link',"
                "'active','disabled','locked')",
                name="ck_patient_status"),
            sa.UniqueConstraint("organization_id", "identifier_kind",
                                "identifier_normalised",
                                name="uq_patient_accounts_identifier"),
        )
    inspector = sa.inspect(connection)
    indexes = {i["name"] for i in inspector.get_indexes(ACCOUNTS)}
    if "uq_patient_accounts_patient" not in indexes:
        op.create_index("uq_patient_accounts_patient", ACCOUNTS,
                        ["organization_id", "patient_id"], unique=True,
                        postgresql_where=sa.text("patient_id IS NOT NULL"))
    if "idx_patient_accounts_org" not in indexes:
        op.create_index("idx_patient_accounts_org", ACCOUNTS,
                        ["organization_id"])

    if inspector.has_table(CHALLENGES):
        cols = {c["name"] for c in inspector.get_columns(CHALLENGES)}
        if "patient_account_id" in cols and not _has_constraint(
                connection, CHALLENGES, CHALLENGE_FK, "f"):
            op.create_foreign_key(CHALLENGE_FK, CHALLENGES, ACCOUNTS,
                                  ["patient_account_id"], ["id"])


def downgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if inspector.has_table(CHALLENGES) and _has_constraint(
            connection, CHALLENGES, CHALLENGE_FK, "f"):
        op.drop_constraint(CHALLENGE_FK, CHALLENGES, type_="foreignkey")
    if inspector.has_table(ACCOUNTS):
        op.drop_index("idx_patient_accounts_org", table_name=ACCOUNTS)
        op.drop_index("uq_patient_accounts_patient", table_name=ACCOUNTS)
        op.drop_table(ACCOUNTS)
    if inspector.has_table("patients"):
        if PATIENT_INDEX in {i["name"] for i in
                             inspector.get_indexes("patients")}:
            op.drop_index(PATIENT_INDEX, table_name="patients")
    if inspector.has_table("organizations"):
        if ORG_SETTING in {c["name"] for c in
                           inspector.get_columns("organizations")}:
            op.drop_column("organizations", ORG_SETTING)

