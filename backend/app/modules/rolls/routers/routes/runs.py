from typing import Annotated
from uuid import UUID

from fastapi import APIRouter
from fastapi_filter import FilterDepends
from fastapi_pagination import Page

from app.core.db import DbSession
from app.modules.rolls.filters import RecordFilter
from app.modules.rolls.schemas import RecordRead, RunRead
from app.modules.rolls.services import RecordService, RunService

router = APIRouter()


@router.get("/{run_id}")
async def get_run(run_id: UUID, db: DbSession) -> RunRead:
    """Get run state as reported by its worker."""
    return await RunService(db).get(run_id)


@router.get("/{run_id}/records")
async def list_run_records(
    run_id: UUID,
    db: DbSession,
    filters: Annotated[RecordFilter, FilterDepends(RecordFilter)],
) -> Page[RecordRead]:
    """List keyed records produced by the run."""
    await RunService(db).get(run_id)
    filters.run_id = run_id
    return await RecordService(db).list_page(filters)
