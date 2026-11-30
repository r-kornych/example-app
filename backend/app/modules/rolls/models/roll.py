import uuid

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_mixins import CreatedUpdatedFieldsMixin, UUIDPrimaryKeyMixin


class RollModel(UUIDPrimaryKeyMixin, CreatedUpdatedFieldsMixin, Base):
    __tablename__ = "rolls__roll"
    __table_args__ = (UniqueConstraint("project_id", "name"),)

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects__project.id", ondelete="RESTRICT"), index=True)
    profile_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("profiles__profile.id", ondelete="RESTRICT"), index=True)
    name: Mapped[str] = mapped_column(String(255))
    source_location: Mapped[str] = mapped_column(String(1024))
    page_count: Mapped[int] = mapped_column(Integer, default=0)
