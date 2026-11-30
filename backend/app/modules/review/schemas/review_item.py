from uuid import UUID

from pydantic import Field

from app.core.schemas import BaseSchema, ReadSchema
from app.modules.review.constants import ReviewItemState


class ReviewItemCreate(BaseSchema):
    record_id: UUID
    field_name: str = Field(min_length=1, max_length=255)
    reason: str
    confidence: float = Field(ge=0, le=1)


class ReviewItemRead(ReadSchema):
    project_id: UUID
    run_id: UUID
    record_id: UUID
    field_name: str
    reason: str
    confidence: float
    state: ReviewItemState
