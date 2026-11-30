"""profiles initial

Revision ID: e276142d3c58
Revises:
Create Date: 2026-11-20 11:04:01.879913

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "e276142d3c58"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = ("profiles",)
# The foreign key below needs the projects table to exist first.
depends_on: str | Sequence[str] | None = "31a4c448a809"


def upgrade() -> None:
    op.create_table(
        "profiles__profile",
        sa.Column("project_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("form_type", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects__project.id"],
            name=op.f("fk__profiles__profile__project_id__projects__project"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk__profiles__profile")),
        sa.UniqueConstraint("project_id", "name", name=op.f("uq__profiles__profile__project_id_name")),
    )
    op.create_index(op.f("ix__profiles__profile__project_id"), "profiles__profile", ["project_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix__profiles__profile__project_id"), table_name="profiles__profile")
    op.drop_table("profiles__profile")
