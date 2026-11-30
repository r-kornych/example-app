from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, status
from fastapi_filter import FilterDepends
from fastapi_pagination import Page

from app.core.db import DbSession
from app.modules.rolls.filters import RollFilter
from app.modules.rolls.schemas import RollCreate, RollRead, RunRead
from app.modules.rolls.services import RollService, RunService

router = APIRouter()


@router.get("")
async def list_rolls(db: DbSession, filters: Annotated[RollFilter, FilterDepends(RollFilter)]) -> Page[RollRead]:
    """List rolls with filters and pagination."""
    return await RollService(db).list_page(filters)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_roll(data: RollCreate, db: DbSession) -> RollRead:
    """Register a roll in a project and assign it to one of the project's profiles."""
    return await RollService(db).create(data)


@router.get("/{roll_id}")
async def get_roll(roll_id: UUID, db: DbSession) -> RollRead:
    """Get one roll by id."""
    return await RollService(db).get(roll_id)


@router.post("/{roll_id}/runs", status_code=status.HTTP_201_CREATED)
async def create_run(roll_id: UUID, db: DbSession) -> RunRead:
    """Create a queued run of the roll. Estimate gate, profile pinning and enqueueing come next."""
    return await RunService(db).create_for_roll(roll_id)
