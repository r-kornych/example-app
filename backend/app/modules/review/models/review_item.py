import uuid

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_mixins import CreatedUpdatedFieldsMixin, UUIDPrimaryKeyMixin
from app.modules.review.constants import ReviewItemState


class ReviewItemModel(UUIDPrimaryKeyMixin, CreatedUpdatedFieldsMixin, Base):
    __tablename__ = "review__review_item"

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects__project.id", ondelete="RESTRICT"), index=True)
    run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("rolls__run.id", ondelete="RESTRICT"), index=True)
    record_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("rolls__record.id", ondelete="RESTRICT"), index=True)
    field_name: Mapped[str] = mapped_column(String(255))
    reason: Mapped[str] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float)
    state: Mapped[str] = mapped_column(String(32), default=ReviewItemState.OPEN)
