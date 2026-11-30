from pydantic import BaseModel, Field


class KeyedRecord(BaseModel):
    page_id: str
    values: dict[str, str | None]
    warnings: list[str] = Field(default_factory=list)


class ReviewItem(BaseModel):
    page_id: str
    field_name: str
    reason: str
    confidence: float
