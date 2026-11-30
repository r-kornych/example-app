import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_mixins import CreatedUpdatedFieldsMixin, UUIDPrimaryKeyMixin
from app.modules.rolls.constants import RunState


class RunModel(UUIDPrimaryKeyMixin, CreatedUpdatedFieldsMixin, Base):
    __tablename__ = "rolls__run"

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects__project.id", ondelete="RESTRICT"), index=True)
    roll_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("rolls__roll.id", ondelete="RESTRICT"), index=True)
    state: Mapped[str] = mapped_column(String(32), default=RunState.QUEUED)
    state_reason: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
