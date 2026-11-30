from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import raise_business_error
from app.modules.pricing.schemas import RunEstimateRead, RunEstimateRequest
from app.modules.pricing.services.human_rate_service import HumanRateService
from app.modules.pricing.services.llm_price_service import LLMPriceService
from app.modules.pricing.utils.cost_calculation import calculate_human_review_cost, calculate_llm_cost


class EstimateService:
    """Combines LLM and human pricing into one run estimate."""

    def __init__(self, db: AsyncSession) -> None:
        self.llm_price_service = LLMPriceService(db)
        self.human_rate_service = HumanRateService(db)

    async def estimate_run(self, request: RunEstimateRequest) -> RunEstimateRead:
        moment = request.at or datetime.now(UTC)
        llm_price = await self.llm_price_service.get_effective_price(
            provider=request.provider,
            model_name=request.model_name,
            at=moment,
        )
        llm_cost = calculate_llm_cost(
            input_tokens=request.pages_count * request.input_tokens_per_page,
            output_tokens=request.pages_count * request.output_tokens_per_page,
            input_price_per_million_tokens=llm_price.input_price_per_million_tokens,
            output_price_per_million_tokens=llm_price.output_price_per_million_tokens,
            batch_discount_percent=llm_price.batch_discount_percent,
            use_batch=request.use_batch,
        )

        human_rate_id = None
        human_cost = Decimal(0)
        if request.review_fields_count:
            human_rate = await self.human_rate_service.get_effective_rate(role=request.review_role, at=moment)
            if human_rate.currency != llm_price.currency:
                raise_business_error(f"Currency mismatch: LLM {llm_price.currency}, human {human_rate.currency}")
            human_rate_id = human_rate.id
            human_cost = calculate_human_review_cost(
                fields_count=request.review_fields_count,
                seconds_per_field=human_rate.seconds_per_field,
                hourly_rate=human_rate.hourly_rate,
            )

        return RunEstimateRead(
            llm_price_id=llm_price.id,
            human_rate_id=human_rate_id,
            llm_cost=llm_cost,
            human_cost=human_cost,
            total_cost=llm_cost + human_cost,
            currency=llm_price.currency,
        )
