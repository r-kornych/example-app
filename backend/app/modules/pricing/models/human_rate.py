from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_mixins import CreatedUpdatedFieldsMixin, UUIDPrimaryKeyMixin
from app.modules.pricing.constants import DEFAULT_CURRENCY


class HumanRateModel(UUIDPrimaryKeyMixin, CreatedUpdatedFieldsMixin, Base):
    __tablename__ = "pricing__human_rate"
    __table_args__ = (UniqueConstraint("role", "effective_from"),)

    role: Mapped[str] = mapped_column(String(32))
    hourly_rate: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    seconds_per_field: Mapped[int] = mapped_column(Integer)
    effective_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    currency: Mapped[str] = mapped_column(String(3), default=DEFAULT_CURRENCY)
