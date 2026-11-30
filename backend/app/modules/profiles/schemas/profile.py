from uuid import UUID

from pydantic import Field

from app.core.schemas import BaseSchema, ReadSchema


class ProfileCreate(BaseSchema):
    project_id: UUID
    name: str = Field(min_length=1, max_length=255)
    form_type: str = Field(min_length=1, max_length=255)
    description: str | None = None


class ProfileUpdate(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    form_type: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None


class ProfileRead(ReadSchema):
    project_id: UUID
    name: str
    form_type: str
    description: str | None
