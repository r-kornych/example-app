from decimal import ROUND_HALF_UP, Decimal

MONEY_PRECISION = Decimal("0.000001")


def round_money(amount: Decimal) -> Decimal:
    return amount.quantize(MONEY_PRECISION, rounding=ROUND_HALF_UP)
