from uuid import UUID

from pydantic import Field

from app.core.schemas import BaseSchema, ReadSchema


class RecordWrite(BaseSchema):
    page_id: str = Field(min_length=1, max_length=255)
    values: dict[str, str | None]
    warnings: list[str] = Field(default_factory=list)


class RecordRead(ReadSchema):
    run_id: UUID
    page_id: str
    values: dict[str, str | None]
    warnings: list[str]
