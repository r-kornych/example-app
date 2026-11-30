from uuid import UUID

from fastapi_filter.contrib.sqlalchemy import Filter
from pydantic import Field

from app.modules.rolls.models import RecordModel


class RecordFilter(Filter):
    run_id: UUID | None = None
    order_by: list[str] = Field(default=["page_id"])

    class Constants(Filter.Constants):
        model = RecordModel
