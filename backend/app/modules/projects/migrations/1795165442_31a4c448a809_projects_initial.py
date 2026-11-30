"""projects initial

Revision ID: 31a4c448a809
Revises:
Create Date: 2026-11-20 11:04:01.879913

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "31a4c448a809"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = ("projects",)
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "projects__project",
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("client_input_location", sa.String(length=1024), nullable=True),
        sa.Column("client_output_location", sa.String(length=1024), nullable=True),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("daily_sample_budget", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk__projects__project")),
        sa.UniqueConstraint("name", name=op.f("uq__projects__project__name")),
    )


def downgrade() -> None:
    op.drop_table("projects__project")
