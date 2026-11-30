from uuid import UUID

from fastapi_filter.contrib.sqlalchemy import Filter
from pydantic import Field

from app.modules.rolls.models import RollModel


class RollFilter(Filter):
    project_id: UUID | None = None
    profile_id: UUID | None = None
    search: str | None = None
    order_by: list[str] = Field(default=["-created_at"])

    class Constants(Filter.Constants):
        model = RollModel
        search_model_fields = ("name",)
