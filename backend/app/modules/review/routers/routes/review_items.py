from typing import Annotated

from fastapi import APIRouter
from fastapi_filter import FilterDepends
from fastapi_pagination import Page

from app.core.db import DbSession
from app.modules.review.filters import ReviewItemFilter
from app.modules.review.schemas import ReviewItemRead
from app.modules.review.services import ReviewItemService

router = APIRouter()


@router.get("")
async def list_review_items(
    db: DbSession,
    filters: Annotated[ReviewItemFilter, FilterDepends(ReviewItemFilter)],
) -> Page[ReviewItemRead]:
    """List fields routed to human review."""
    return await ReviewItemService(db).list_page(filters)
