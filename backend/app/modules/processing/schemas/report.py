from pydantic import Field

from app.core.schemas import BaseSchema
from app.modules.rolls.schemas import RunState


class RunStateReport(BaseSchema):
    state: RunState
    reason: str | None = None


class RecordReport(BaseSchema):
    page_id: str = Field(min_length=1, max_length=255)
    values: dict[str, str | None]
    warnings: list[str] = Field(default_factory=list)


class ReviewItemReport(BaseSchema):
    page_id: str
    field_name: str = Field(min_length=1, max_length=255)
    reason: str
    confidence: float = Field(ge=0, le=1)


class RunResultsReport(BaseSchema):
    """Results of a run as sent by its worker; this JSON is the contract with the pipeline's ResultsSink."""

    records: list[RecordReport]
    review_items: list[ReviewItemReport] = Field(default_factory=list)
