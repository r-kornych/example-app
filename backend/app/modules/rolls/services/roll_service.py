from uuid import UUID

from fastapi_pagination import Page
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.modules.profiles.services import ProfileService
from app.modules.projects.services import ProjectService
from app.modules.rolls.exceptions import ProfileOfAnotherProjectError, RollNameTakenError
from app.modules.rolls.filters import RollFilter
from app.modules.rolls.models import RollModel
from app.modules.rolls.repositories import RollRepository
from app.modules.rolls.schemas import RollCreate, RollRead


class RollService:
    def __init__(self, db: AsyncSession) -> None:
        self.repository = RollRepository(db)
        self.project_service = ProjectService(db)
        self.profile_service = ProfileService(db)

    async def get(self, roll_id: UUID) -> RollModel:
        roll = await self.repository.get_by_id(id=roll_id)
        if roll is None:
            raise NotFoundError("Roll not found")
        return roll

    async def list_page(self, filters: RollFilter) -> Page[RollRead]:
        return await self.repository.get_paginated(filters=filters)

    async def create(self, data: RollCreate) -> RollModel:
        await self.project_service.ensure_exists(data.project_id)
        profile = await self.profile_service.get(data.profile_id)
        if profile.project_id != data.project_id:
            raise ProfileOfAnotherProjectError("The profile belongs to another project")
        if await self.repository.count_all(filter_params={"project_id": data.project_id, "name": data.name}):
            raise RollNameTakenError(f"Roll '{data.name}' already exists in this project")
        return await self.repository.create(values=data.model_dump())
