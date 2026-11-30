from collections.abc import Sequence
from datetime import datetime
from uuid import UUID

from fastapi_pagination import Page
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.pricing.exceptions import DuplicatePriceError, PriceNotFoundError
from app.modules.pricing.filters import LLMPriceFilter
from app.modules.pricing.models import LLMPriceModel
from app.modules.pricing.repositories import LLMPriceRepository
from app.modules.pricing.schemas import LLMPriceCreate, LLMPriceRead


class LLMPriceService:
    def __init__(self, db: AsyncSession) -> None:
        self.repository = LLMPriceRepository(db)

    async def get(self, price_id: UUID) -> LLMPriceModel:
        price = await self.repository.get_by_id(id=price_id)
        if price is None:
            raise PriceNotFoundError("LLM price not found")
        return price

    async def list_page(self, filters: LLMPriceFilter) -> Page[LLMPriceRead]:
        return await self.repository.get_paginated(filters=filters)

    async def create(self, data: LLMPriceCreate) -> LLMPriceModel:
        duplicates_count = await self.repository.count_all(
            filter_params={
                "provider": data.provider,
                "model_name": data.model_name,
                "effective_from": data.effective_from,
            },
        )
        if duplicates_count:
            raise DuplicatePriceError(
                "LLM price for this date already exists; add an entry with a later 'effective_from'"
            )
        price = await self.repository.create(values=data.model_dump())
        return price

    async def get_effective_price(self, *, provider: str, model_name: str, at: datetime) -> LLMPriceModel:
        price = await self.repository.get_effective_price(provider=provider, model_name=model_name, at=at)
        if price is None:
            raise PriceNotFoundError(f"No LLM price for {provider}/{model_name} at {at.isoformat()}")
        return price

    async def get_known_providers(self) -> Sequence[str]:
        return await self.repository.get_known_providers()
