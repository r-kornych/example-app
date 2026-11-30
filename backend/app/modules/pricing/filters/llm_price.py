from fastapi_filter.contrib.sqlalchemy import Filter
from pydantic import Field

from app.modules.pricing.models import LLMPriceModel


class LLMPriceFilter(Filter):
    provider: str | None = None
    model_name: str | None = None
    search: str | None = None
    order_by: list[str] = Field(default=["-effective_from"])

    class Constants(Filter.Constants):
        model = LLMPriceModel
        search_model_fields = ("provider", "model_name")
