from datetime import date

from fastapi_filter.contrib.sqlalchemy import Filter
from pydantic import Field

from app.modules.projects.models import ProjectModel


class ProjectFilter(Filter):
    search: str | None = None
    deadline__gte: date | None = None
    deadline__lte: date | None = None
    order_by: list[str] = Field(default=["-created_at"])

    class Constants(Filter.Constants):
        model = ProjectModel
        search_model_fields = ("name",)
