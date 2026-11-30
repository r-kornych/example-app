"""restrict project foreign key

A project must not silently cascade-delete profiles: cleanup goes child-to-parent explicitly.

Revision ID: 70cb14e04e6a
Revises: e276142d3c58
Create Date: 2026-11-22 11:02:51.974302

"""

from collections.abc import Sequence

from alembic import op

revision: str = "70cb14e04e6a"
down_revision: str | Sequence[str] | None = "e276142d3c58"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

FOREIGN_KEY_NAME = "fk__profiles__profile__project_id__projects__project"


def replace_project_foreign_key(ondelete: str) -> None:
    op.drop_constraint(FOREIGN_KEY_NAME, "profiles__profile", type_="foreignkey")
    op.create_foreign_key(
        FOREIGN_KEY_NAME,
        "profiles__profile",
        "projects__project",
        ["project_id"],
        ["id"],
        ondelete=ondelete,
    )


def upgrade() -> None:
    replace_project_foreign_key("RESTRICT")


def downgrade() -> None:
    replace_project_foreign_key("CASCADE")
