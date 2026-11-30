from decimal import Decimal

from app.modules.pricing.utils.cost_calculation import calculate_human_review_cost, calculate_llm_cost


def test_llm_cost_calculation() -> None:
    cost = calculate_llm_cost(
        input_tokens=2_000_000,
        output_tokens=500_000,
        input_price_per_million_tokens=Decimal(3),
        output_price_per_million_tokens=Decimal(15),
    )
    assert cost == Decimal("13.500000")


def test_llm_cost_applies_batch_discount_only_for_batch() -> None:
    prices = {
        "input_tokens": 1_000_000,
        "output_tokens": 0,
        "input_price_per_million_tokens": Decimal(10),
        "output_price_per_million_tokens": Decimal(0),
        "batch_discount_percent": Decimal(50),
    }
    assert calculate_llm_cost(**prices, use_batch=True) == Decimal("5.000000")
    assert calculate_llm_cost(**prices, use_batch=False) == Decimal("10.000000")


def test_human_review_cost_calculation() -> None:
    cost = calculate_human_review_cost(fields_count=360, seconds_per_field=10, hourly_rate=Decimal(12))
    assert cost == Decimal("12.000000")
