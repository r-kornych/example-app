from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import select

from app.core.repository import SQLAlchemyRepository
from app.modules.pricing.models import LLMPriceModel


class LLMPriceRepository(SQLAlchemyRepository[LLMPriceModel]):
    model = LLMPriceModel

    async def get_effective_price(self, *, provider: str, model_name: str, at: datetime) -> LLMPriceModel | None:
        prices = await self.get_all(
            filter_params={"provider": provider, "model_name": model_name, "effective_from": ("le", at)},
            order_params={"effective_from": "desc"},
        )
        return prices[0] if prices else None

    async def get_known_providers(self) -> Sequence[str]:
        result = await self.db.execute(select(LLMPriceModel.provider).distinct().order_by(LLMPriceModel.provider))
        return result.scalars().all()
