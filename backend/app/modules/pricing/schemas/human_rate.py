from datetime import datetime
from decimal import Decimal

from pydantic import Field

from app.core.schemas import BaseSchema, ReadSchema
from app.modules.pricing.constants import DEFAULT_CURRENCY, HumanRole


class HumanRateCreate(BaseSchema):
    role: HumanRole
    hourly_rate: Decimal = Field(ge=0)
    seconds_per_field: int = Field(gt=0)
    effective_from: datetime
    currency: str = Field(default=DEFAULT_CURRENCY, min_length=3, max_length=3)


class HumanRateRead(ReadSchema):
    role: HumanRole
    hourly_rate: Decimal
    seconds_per_field: int
    effective_from: datetime
    currency: str
