from uuid import UUID

from fastapi_filter.contrib.sqlalchemy import Filter
from pydantic import Field

from app.modules.profiles.models import ProfileModel


class ProfileFilter(Filter):
    project_id: UUID | None = None
    form_type: str | None = None
    search: str | None = None
    order_by: list[str] = Field(default=["-created_at"])

    class Constants(Filter.Constants):
        model = ProfileModel
        search_model_fields = ("name",)
