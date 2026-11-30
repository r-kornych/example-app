from fastapi_filter.contrib.sqlalchemy import Filter
from pydantic import Field

from app.modules.pricing.constants import HumanRole
from app.modules.pricing.models import HumanRateModel


class HumanRateFilter(Filter):
    role: HumanRole | None = None
    order_by: list[str] = Field(default=["-effective_from"])

    class Constants(Filter.Constants):
        model = HumanRateModel
