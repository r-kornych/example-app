from datetime import date
from decimal import Decimal

from pydantic import Field

from app.core.schemas import BaseSchema, ReadSchema


class ProjectCreate(BaseSchema):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    client_input_location: str | None = None
    client_output_location: str | None = None
    deadline: date | None = None
    daily_sample_budget: Decimal = Field(default=Decimal(0), ge=0)


class ProjectUpdate(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    client_input_location: str | None = None
    client_output_location: str | None = None
    deadline: date | None = None
    daily_sample_budget: Decimal | None = Field(default=None, ge=0)


class ProjectRead(ReadSchema):
    name: str
    description: str | None
    client_input_location: str | None
    client_output_location: str | None
    deadline: date | None
    daily_sample_budget: Decimal
