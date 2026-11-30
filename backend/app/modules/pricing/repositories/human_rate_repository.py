from datetime import datetime

from app.core.repository import SQLAlchemyRepository
from app.modules.pricing.models import HumanRateModel


class HumanRateRepository(SQLAlchemyRepository[HumanRateModel]):
    model = HumanRateModel

    async def get_effective_rate(self, *, role: str, at: datetime) -> HumanRateModel | None:
        rates = await self.get_all(
            filter_params={"role": role, "effective_from": ("le", at)},
            order_params={"effective_from": "desc"},
        )
        return rates[0] if rates else None
