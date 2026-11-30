from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import Field

from app.core.schemas import BaseSchema
from app.modules.pricing.constants import DEFAULT_CURRENCY, HumanRole


class RunEstimateRequest(BaseSchema):
    provider: str
    model_name: str
    pages_count: int = Field(ge=0)
    input_tokens_per_page: int = Field(ge=0)
    output_tokens_per_page: int = Field(ge=0)
    use_batch: bool = True
    review_fields_count: int = Field(default=0, ge=0)
    review_role: HumanRole = HumanRole.REVIEWER
    at: datetime | None = None


class RunEstimateRead(BaseSchema):
    llm_price_id: UUID
    human_rate_id: UUID | None
    llm_cost: Decimal
    human_cost: Decimal
    total_cost: Decimal
    currency: str = DEFAULT_CURRENCY
