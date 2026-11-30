import uuid

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_mixins import CreatedUpdatedFieldsMixin, UUIDPrimaryKeyMixin


class ProfileModel(UUIDPrimaryKeyMixin, CreatedUpdatedFieldsMixin, Base):
    __tablename__ = "profiles__profile"
    __table_args__ = (UniqueConstraint("project_id", "name"),)

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects__project.id", ondelete="RESTRICT"), index=True)
    name: Mapped[str] = mapped_column(String(255))
    form_type: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
