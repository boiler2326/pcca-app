"""tuition invoices payments

Revision ID: e2370d232c9a
Revises: 0001_init
Create Date: 2026-02-18 22:46:03.148723

"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = 'e2370d232c9a'
down_revision = '0001_init'
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "tuition_plans" not in tables:
        op.create_table(
            "tuition_plans",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("student_id", sa.Integer(), nullable=False),
            sa.Column("school_year", sa.String(length=9), nullable=False),
            sa.Column("annual_amount", sa.Numeric(precision=10, scale=2), nullable=False),
            sa.Column("billing_frequency", sa.String(length=20), nullable=False),
            sa.Column("installments", sa.Integer(), nullable=False),
            sa.Column("start_date", sa.Date(), nullable=False),
            sa.Column("notes", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
            sa.PrimaryKeyConstraint("id"),
        )
        tables.add("tuition_plans")

    if "invoices" not in tables:
        op.create_table(
            "invoices",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("tuition_plan_id", sa.Integer(), nullable=False),
            sa.Column("due_date", sa.Date(), nullable=False),
            sa.Column("amount_due", sa.Numeric(precision=10, scale=2), nullable=False),
            sa.Column("memo", sa.String(length=200), nullable=False),
            sa.Column("status", sa.String(length=20), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.ForeignKeyConstraint(["tuition_plan_id"], ["tuition_plans.id"]),
            sa.PrimaryKeyConstraint("id"),
        )
        tables.add("invoices")

    if "payments" not in tables:
        op.create_table(
            "payments",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("invoice_id", sa.Integer(), nullable=False),
            sa.Column("paid_on", sa.Date(), nullable=False),
            sa.Column("amount", sa.Numeric(precision=10, scale=2), nullable=False),
            sa.Column("method", sa.String(length=30), nullable=False),
            sa.Column("reference", sa.String(length=100), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.ForeignKeyConstraint(["invoice_id"], ["invoices.id"]),
            sa.PrimaryKeyConstraint("id"),
        )

    inspector = sa.inspect(bind)
    idx = {row["name"] for row in inspector.get_indexes("tuition_plans")} if "tuition_plans" in set(inspector.get_table_names()) else set()
    if "ix_tuition_plans_student_id" not in idx:
        op.create_index(op.f("ix_tuition_plans_student_id"), "tuition_plans", ["student_id"], unique=False)

    idx = {row["name"] for row in inspector.get_indexes("invoices")} if "invoices" in set(inspector.get_table_names()) else set()
    if "ix_invoices_tuition_plan_id" not in idx:
        op.create_index(op.f("ix_invoices_tuition_plan_id"), "invoices", ["tuition_plan_id"], unique=False)

    idx = {row["name"] for row in inspector.get_indexes("payments")} if "payments" in set(inspector.get_table_names()) else set()
    if "ix_payments_invoice_id" not in idx:
        op.create_index(op.f("ix_payments_invoice_id"), "payments", ["invoice_id"], unique=False)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "payments" in tables:
        idx = {row["name"] for row in inspector.get_indexes("payments")}
        if op.f("ix_payments_invoice_id") in idx:
            op.drop_index(op.f("ix_payments_invoice_id"), table_name="payments")
        op.drop_table("payments")

    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())
    if "invoices" in tables:
        idx = {row["name"] for row in inspector.get_indexes("invoices")}
        if op.f("ix_invoices_tuition_plan_id") in idx:
            op.drop_index(op.f("ix_invoices_tuition_plan_id"), table_name="invoices")
        op.drop_table("invoices")

    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())
    if "tuition_plans" in tables:
        idx = {row["name"] for row in inspector.get_indexes("tuition_plans")}
        if op.f("ix_tuition_plans_student_id") in idx:
            op.drop_index(op.f("ix_tuition_plans_student_id"), table_name="tuition_plans")
        op.drop_table("tuition_plans")
