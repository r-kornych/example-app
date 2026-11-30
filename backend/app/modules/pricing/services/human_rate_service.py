from datetime import datetime
from uuid import UUID

from fastapi_pagination import Page
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.pricing.exceptions import DuplicatePriceError, PriceNotFoundError
from app.modules.pricing.filters import HumanRateFilter
from app.modules.pricing.models import HumanRateModel
from app.modules.pricing.repositories import HumanRateRepository
from app.modules.pricing.schemas import HumanRateCreate, HumanRateRead


class HumanRateService:
    def __init__(self, db: AsyncSession) -> None:
        self.repository = HumanRateRepository(db)

    async def get(self, rate_id: UUID) -> HumanRateModel:
        rate = await self.repository.get_by_id(id=rate_id)
        if rate is None:
            raise PriceNotFoundError("Human rate not found")
        return rate

    async def list_page(self, filters: HumanRateFilter) -> Page[HumanRateRead]:
        return await self.repository.get_paginated(filters=filters)

    async def create(self, data: HumanRateCreate) -> HumanRateModel:
        duplicates_count = await self.repository.count_all(
            filter_params={"role": data.role, "effective_from": data.effective_from},
        )
        if duplicates_count:
            raise DuplicatePriceError(
                "Human rate for this date already exists; add an entry with a later 'effective_from'"
            )
        rate = await self.repository.create(values=data.model_dump())
        return rate

    async def get_effective_rate(self, *, role: str, at: datetime) -> HumanRateModel:
        rate = await self.repository.get_effective_rate(role=role, at=at)
        if rate is None:
            raise PriceNotFoundError(f"No human rate for role '{role}' at {at.isoformat()}")
        return rate
