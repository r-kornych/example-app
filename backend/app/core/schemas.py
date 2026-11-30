from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ReadSchema(BaseSchema):
    """Base for response schemas of models built with the core mixins."""

    id: UUID
    created_at: datetime
    updated_at: datetime | None = None
