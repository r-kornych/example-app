from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, status
from fastapi_filter import FilterDepends
from fastapi_pagination import Page

from app.core.db import DbSession
from app.modules.pricing.filters import LLMPriceFilter
from app.modules.pricing.schemas import LLMPriceCreate, LLMPriceRead
from app.modules.pricing.services import LLMPriceService

router = APIRouter()


@router.get("")
async def list_llm_prices(
    db: DbSession,
    filters: Annotated[LLMPriceFilter, FilterDepends(LLMPriceFilter)],
) -> Page[LLMPriceRead]:
    """List LLM token prices with filters and pagination."""
    return await LLMPriceService(db).list_page(filters)


@router.get("/providers")
async def list_llm_providers(db: DbSession) -> list[str]:
    """List all LLM providers that have prices."""
    return list(await LLMPriceService(db).get_known_providers())


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_llm_price(data: LLMPriceCreate, db: DbSession) -> LLMPriceRead:
    """Add a new LLM price; changes are new rows with a later 'effective_from'."""
    return await LLMPriceService(db).create(data)


@router.get("/{price_id}")
async def get_llm_price(price_id: UUID, db: DbSession) -> LLMPriceRead:
    """Get one LLM price by id."""
    return await LLMPriceService(db).get(price_id)
