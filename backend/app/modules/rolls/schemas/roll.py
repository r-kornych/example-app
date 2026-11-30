from uuid import UUID

from pydantic import Field

from app.core.schemas import BaseSchema, ReadSchema


class RollCreate(BaseSchema):
    project_id: UUID
    profile_id: UUID
    name: str = Field(min_length=1, max_length=255)
    source_location: str = Field(min_length=1, max_length=1024)
    page_count: int = Field(default=0, ge=0)


class RollRead(ReadSchema):
    project_id: UUID
    profile_id: UUID
    name: str
    source_location: str
    page_count: int
