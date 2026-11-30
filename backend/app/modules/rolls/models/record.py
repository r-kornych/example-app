import uuid

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_mixins import CreatedUpdatedFieldsMixin, UUIDPrimaryKeyMixin


class RecordModel(UUIDPrimaryKeyMixin, CreatedUpdatedFieldsMixin, Base):
    """Keyed fields of one page produced by a run. Replaced as a whole when the run reports again."""

    __tablename__ = "rolls__record"
    __table_args__ = (UniqueConstraint("run_id", "page_id"),)

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects__project.id", ondelete="RESTRICT"), index=True)
    run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("rolls__run.id", ondelete="CASCADE"), index=True)
    page_id: Mapped[str] = mapped_column(String(255))
    values: Mapped[dict[str, str | None]] = mapped_column(JSONB)
    warnings: Mapped[list[str]] = mapped_column(JSONB, default=list)
