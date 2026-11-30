from uuid import UUID

from fastapi_pagination import Page
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rolls.filters import RecordFilter
from app.modules.rolls.models import RunModel
from app.modules.rolls.repositories import RecordRepository
from app.modules.rolls.schemas import RecordRead, RecordWrite


class RecordService:
    def __init__(self, db: AsyncSession) -> None:
        self.repository = RecordRepository(db)

    async def list_page(self, filters: RecordFilter) -> Page[RecordRead]:
        return await self.repository.get_paginated(filters=filters)

    async def replace_for_run(self, run: RunModel, records: list[RecordWrite]) -> dict[str, UUID]:
        """Replace all records of the run; returns record ids by page id."""
        await self.repository.delete_all(filter_params={"run_id": run.id})
        if not records:
            return {}
        created_records = await self.repository.bulk_create(
            values=[{"project_id": run.project_id, "run_id": run.id, **record.model_dump()} for record in records],
            return_created=True,
        )
        return {record.page_id: record.id for record in created_records}
