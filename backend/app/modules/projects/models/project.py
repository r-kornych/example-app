from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_mixins import CreatedUpdatedFieldsMixin, UUIDPrimaryKeyMixin


class ProjectModel(UUIDPrimaryKeyMixin, CreatedUpdatedFieldsMixin, Base):
    __tablename__ = "projects__project"

    name: Mapped[str] = mapped_column(String(255), unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    client_input_location: Mapped[str | None] = mapped_column(String(1024))
    client_output_location: Mapped[str | None] = mapped_column(String(1024))
    deadline: Mapped[date | None] = mapped_column(Date)
    daily_sample_budget: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal(0))
