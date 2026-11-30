"""pricing initial

Revision ID: b96b222e5813
Revises:
Create Date: 2026-11-20 11:04:01.879913

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b96b222e5813"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = ("pricing",)
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "pricing__human_rate",
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("hourly_rate", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("seconds_per_field", sa.Integer(), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("effective_from", sa.DateTime(timezone=True), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk__pricing__human_rate")),
        sa.UniqueConstraint("role", "effective_from", name=op.f("uq__pricing__human_rate__role_effective_from")),
    )
    op.create_index(
        op.f("ix__pricing__human_rate__effective_from"), "pricing__human_rate", ["effective_from"], unique=False
    )
    op.create_table(
        "pricing__llm_price",
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("model_name", sa.String(length=255), nullable=False),
        sa.Column("input_price_per_million_tokens", sa.Numeric(precision=12, scale=6), nullable=False),
        sa.Column("output_price_per_million_tokens", sa.Numeric(precision=12, scale=6), nullable=False),
        sa.Column("batch_discount_percent", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("effective_from", sa.DateTime(timezone=True), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk__pricing__llm_price")),
        sa.UniqueConstraint(
            "provider",
            "model_name",
            "effective_from",
            name=op.f("uq__pricing__llm_price__provider_model_name_effective_from"),
        ),
    )
    op.create_index(
        op.f("ix__pricing__llm_price__effective_from"), "pricing__llm_price", ["effective_from"], unique=False
    )
    op.create_index(op.f("ix__pricing__llm_price__model_name"), "pricing__llm_price", ["model_name"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix__pricing__llm_price__model_name"), table_name="pricing__llm_price")
    op.drop_index(op.f("ix__pricing__llm_price__effective_from"), table_name="pricing__llm_price")
    op.drop_table("pricing__llm_price")
    op.drop_index(op.f("ix__pricing__human_rate__effective_from"), table_name="pricing__human_rate")
    op.drop_table("pricing__human_rate")
