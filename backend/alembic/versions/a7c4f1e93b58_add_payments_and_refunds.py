"""add_payments_and_refunds

Revision ID: a7c4f1e93b58
Revises: f4b2d8e6a1c9
Create Date: 2026-12-16

VS-13: the append-only money trail — one capture table, one refund/reversal
table, one reconciliation-reference table.  Forward-only and idempotent: three
new tables with their checks and indexes; no existing row is read or rewritten.
No card column exists in any of them.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'a7c4f1e93b58'
down_revision: Union[str, Sequence[str], None] = 'f4b2d8e6a1c9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

PAYMENTS = "payments"
REFUNDS = "payment_refunds"
RECONCILIATION = "payment_reconciliation_refs"


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table(PAYMENTS):
        op.create_table(
            PAYMENTS,
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("organization_id", sa.String(),
                      sa.ForeignKey("organizations.id"), nullable=False),
            sa.Column("branch_id", sa.String(),
                      sa.ForeignKey("branches.id"), nullable=True),
            sa.Column("appointment_id", sa.String(),
                      sa.ForeignKey("appointments.id"), nullable=False),
            sa.Column("patient_id", sa.String(),
                      sa.ForeignKey("patients.id"), nullable=True),
            sa.Column("method", sa.String(20), nullable=False,
                      server_default=sa.text("'cash'")),
            sa.Column("provider", sa.String(60), nullable=True),
            sa.Column("provider_reference", sa.String(120), nullable=True),
            sa.Column("amount_minor", sa.Integer(), nullable=False),
            sa.Column("currency", sa.String(3), nullable=False,
                      server_default=sa.text("'BDT'")),
            sa.Column("idempotency_key", sa.String(120), nullable=False),
            sa.Column("receipt_number", sa.String(40), nullable=False),
            sa.Column("note", sa.String(200), server_default=sa.text("''")),
            sa.Column("recorded_by", sa.String(), nullable=False),
            sa.Column("recorded_role", sa.String(30), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True),
                      server_default=sa.text("now()")),
            sa.CheckConstraint("amount_minor > 0",
                               name="ck_payment_amount_positive"),
            sa.CheckConstraint("currency = 'BDT'", name="ck_payment_currency_bdt"),
            sa.CheckConstraint("method IN ('cash','online')",
                               name="ck_payment_method"),
            sa.UniqueConstraint("organization_id", "idempotency_key",
                                name="uq_payment_org_idempotency"),
            sa.UniqueConstraint("receipt_number",
                                name="payments_receipt_number_key"),
        )
    payment_indexes = {i["name"] for i in sa.inspect(op.get_bind()).get_indexes(PAYMENTS)}
    for name, columns in (("idx_payment_org_created",
                           ["organization_id", "created_at"]),
                          ("idx_payment_appointment", ["appointment_id"]),
                          ("idx_payment_branch", ["branch_id"])):
        if name not in payment_indexes:
            op.create_index(name, PAYMENTS, columns)

    if not inspector.has_table(REFUNDS):
        op.create_table(
            REFUNDS,
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("organization_id", sa.String(),
                      sa.ForeignKey("organizations.id"), nullable=False),
            sa.Column("payment_id", sa.String(),
                      sa.ForeignKey("payments.id"), nullable=False),
            sa.Column("amount_minor", sa.Integer(), nullable=False),
            sa.Column("currency", sa.String(3), nullable=False,
                      server_default=sa.text("'BDT'")),
            sa.Column("kind", sa.String(20), nullable=False,
                      server_default=sa.text("'refund'")),
            sa.Column("reason", sa.String(200), server_default=sa.text("''")),
            sa.Column("idempotency_key", sa.String(120), nullable=False),
            sa.Column("recorded_by", sa.String(), nullable=False),
            sa.Column("recorded_role", sa.String(30), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True),
                      server_default=sa.text("now()")),
            sa.CheckConstraint("amount_minor > 0",
                               name="ck_refund_amount_positive"),
            sa.CheckConstraint("kind IN ('refund','reversal')",
                               name="ck_refund_kind"),
            sa.UniqueConstraint("organization_id", "idempotency_key",
                                name="uq_refund_org_idempotency"),
        )
    refund_indexes = {i["name"] for i in sa.inspect(op.get_bind()).get_indexes(REFUNDS)}
    for name, columns in (("idx_refund_payment", ["payment_id"]),
                          ("idx_refund_org_created",
                           ["organization_id", "created_at"])):
        if name not in refund_indexes:
            op.create_index(name, REFUNDS, columns)

    if not inspector.has_table(RECONCILIATION):
        op.create_table(
            RECONCILIATION,
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("organization_id", sa.String(),
                      sa.ForeignKey("organizations.id"), nullable=False),
            sa.Column("payment_id", sa.String(),
                      sa.ForeignKey("payments.id"), nullable=False),
            sa.Column("provider", sa.String(60), nullable=False),
            sa.Column("provider_reference", sa.String(120), nullable=False),
            sa.Column("settled_amount_minor", sa.Integer(), nullable=False),
            sa.Column("currency", sa.String(3), nullable=False,
                      server_default=sa.text("'BDT'")),
            sa.Column("source", sa.String(30), nullable=False,
                      server_default=sa.text("'provider'")),
            sa.Column("recorded_by", sa.String(),
                      server_default=sa.text("''")),
            sa.Column("created_at", sa.DateTime(timezone=True),
                      server_default=sa.text("now()")),
            sa.CheckConstraint("settled_amount_minor >= 0",
                               name="ck_reconciliation_settled_non_negative"),
            sa.UniqueConstraint("provider", "provider_reference",
                                name="uq_reconciliation_provider_reference"),
        )
    reconciliation_indexes = {
        i["name"] for i in sa.inspect(op.get_bind()).get_indexes(RECONCILIATION)}
    for name, columns in (("idx_reconciliation_payment", ["payment_id"]),
                          ("idx_reconciliation_org", ["organization_id"])):
        if name not in reconciliation_indexes:
            op.create_index(name, RECONCILIATION, columns)


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    for table in (RECONCILIATION, REFUNDS, PAYMENTS):
        if inspector.has_table(table):
            op.drop_table(table)
