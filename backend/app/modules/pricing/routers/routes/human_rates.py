from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, status
from fastapi_filter import FilterDepends
from fastapi_pagination import Page

from app.core.db import DbSession
from app.modules.pricing.filters import HumanRateFilter
from app.modules.pricing.schemas import HumanRateCreate, HumanRateRead
from app.modules.pricing.services import HumanRateService

router = APIRouter()


@router.get("")
async def list_human_rates(
    db: DbSession,
    filters: Annotated[HumanRateFilter, FilterDepends(HumanRateFilter)],
) -> Page[HumanRateRead]:
    """List human review rates with filters and pagination."""
    return await HumanRateService(db).list_page(filters)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_human_rate(data: HumanRateCreate, db: DbSession) -> HumanRateRead:
    """Add a new human rate; changes are new rows with a later 'effective_from'."""
    return await HumanRateService(db).create(data)


@router.get("/{rate_id}")
async def get_human_rate(rate_id: UUID, db: DbSession) -> HumanRateRead:
    """Get one human rate by id."""
    return await HumanRateService(db).get(rate_id)
