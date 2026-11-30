from datetime import datetime
from decimal import Decimal

from pydantic import Field

from app.core.schemas import BaseSchema, ReadSchema
from app.modules.pricing.constants import DEFAULT_CURRENCY


class LLMPriceCreate(BaseSchema):
    provider: str = Field(min_length=1, max_length=64)
    model_name: str = Field(min_length=1, max_length=255)
    input_price_per_million_tokens: Decimal = Field(ge=0)
    output_price_per_million_tokens: Decimal = Field(ge=0)
    batch_discount_percent: Decimal = Field(default=Decimal(0), ge=0, le=100)
    effective_from: datetime
    currency: str = Field(default=DEFAULT_CURRENCY, min_length=3, max_length=3)


class LLMPriceRead(ReadSchema):
    provider: str
    model_name: str
    input_price_per_million_tokens: Decimal
    output_price_per_million_tokens: Decimal
    batch_discount_percent: Decimal
    effective_from: datetime
    currency: str
