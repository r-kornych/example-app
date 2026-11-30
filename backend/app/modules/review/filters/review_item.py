from uuid import UUID

from fastapi_filter.contrib.sqlalchemy import Filter
from pydantic import Field

from app.modules.review.models import ReviewItemModel


class ReviewItemFilter(Filter):
    project_id: UUID | None = None
    run_id: UUID | None = None
    state: str | None = None
    order_by: list[str] = Field(default=["created_at"])

    class Constants(Filter.Constants):
        model = ReviewItemModel
