"""Cost formulas without database or HTTP access."""

from decimal import Decimal

from app.modules.pricing.utils.money import round_money

TOKENS_PER_MILLION = Decimal(1_000_000)
SECONDS_PER_HOUR = Decimal(3600)
ONE_HUNDRED_PERCENT = Decimal(100)


def calculate_llm_cost(
    *,
    input_tokens: int,
    output_tokens: int,
    input_price_per_million_tokens: Decimal,
    output_price_per_million_tokens: Decimal,
    batch_discount_percent: Decimal = Decimal(0),
    use_batch: bool = False,
) -> Decimal:
    input_cost = Decimal(input_tokens) * input_price_per_million_tokens / TOKENS_PER_MILLION
    output_cost = Decimal(output_tokens) * output_price_per_million_tokens / TOKENS_PER_MILLION
    total_cost = input_cost + output_cost
    if use_batch:
        total_cost *= (ONE_HUNDRED_PERCENT - batch_discount_percent) / ONE_HUNDRED_PERCENT
    return round_money(total_cost)


def calculate_human_review_cost(*, fields_count: int, seconds_per_field: int, hourly_rate: Decimal) -> Decimal:
    review_hours = Decimal(fields_count * seconds_per_field) / SECONDS_PER_HOUR
    return round_money(review_hours * hourly_rate)
