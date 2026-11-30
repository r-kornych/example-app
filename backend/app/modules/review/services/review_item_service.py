from uuid import UUID

from fastapi_pagination import Page
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.review.constants import ReviewItemState
from app.modules.review.filters import ReviewItemFilter
from app.modules.review.repositories import ReviewItemRepository
from app.modules.review.schemas import ReviewItemCreate, ReviewItemRead


class ReviewItemService:
    def __init__(self, db: AsyncSession) -> None:
        self.repository = ReviewItemRepository(db)

    async def list_page(self, filters: ReviewItemFilter) -> Page[ReviewItemRead]:
        return await self.repository.get_paginated(filters=filters)

    async def count_signed_off_for_run(self, run_id: UUID) -> int:
        """Items a reviewer has claimed or closed; the pipeline must never overwrite them."""
        return await self.repository.count_all(
            filter_params={"run_id": run_id, "state": ("in", [ReviewItemState.CLAIMED, ReviewItemState.CLOSED])},
        )

    async def delete_open_for_run(self, run_id: UUID) -> None:
        """Drop the run's untouched review items before its records are replaced."""
        await self.repository.delete_all(filter_params={"run_id": run_id, "state": ReviewItemState.OPEN})

    async def create_for_run(self, *, project_id: UUID, run_id: UUID, items: list[ReviewItemCreate]) -> None:
        if not items:
            return
        await self.repository.bulk_create(
            values=[{"project_id": project_id, "run_id": run_id, **item.model_dump()} for item in items],
        )
