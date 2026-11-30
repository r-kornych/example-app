from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_mixins import CreatedUpdatedFieldsMixin, UUIDPrimaryKeyMixin
from app.modules.pricing.constants import DEFAULT_CURRENCY


class LLMPriceModel(UUIDPrimaryKeyMixin, CreatedUpdatedFieldsMixin, Base):
    __tablename__ = "pricing__llm_price"
    __table_args__ = (UniqueConstraint("provider", "model_name", "effective_from"),)

    provider: Mapped[str] = mapped_column(String(64))
    model_name: Mapped[str] = mapped_column(String(255), index=True)
    input_price_per_million_tokens: Mapped[Decimal] = mapped_column(Numeric(12, 6))
    output_price_per_million_tokens: Mapped[Decimal] = mapped_column(Numeric(12, 6))
    batch_discount_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal(0))
    effective_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    currency: Mapped[str] = mapped_column(String(3), default=DEFAULT_CURRENCY)
