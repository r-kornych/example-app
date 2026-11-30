from uuid import UUID

from fastapi_pagination import Page
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, is_foreign_key_violation
from app.modules.profiles.exceptions import ProfileInUseError, ProfileNameTakenError
from app.modules.profiles.filters import ProfileFilter
from app.modules.profiles.models import ProfileModel
from app.modules.profiles.repositories import ProfileRepository
from app.modules.profiles.schemas import ProfileCreate, ProfileRead, ProfileUpdate
from app.modules.projects.services import ProjectService


class ProfileService:
    def __init__(self, db: AsyncSession) -> None:
        self.repository = ProfileRepository(db)
        self.project_service = ProjectService(db)

    async def get(self, profile_id: UUID) -> ProfileModel:
        profile = await self.repository.get_by_id(id=profile_id)
        if profile is None:
            raise NotFoundError("Profile not found")
        return profile

    async def list_page(self, filters: ProfileFilter) -> Page[ProfileRead]:
        return await self.repository.get_paginated(filters=filters)

    async def create(self, data: ProfileCreate) -> ProfileModel:
        await self.project_service.ensure_exists(data.project_id)
        same_name_count = await self.repository.count_all(
            filter_params={"project_id": data.project_id, "name": data.name},
        )
        if same_name_count:
            raise ProfileNameTakenError(f"Profile '{data.name}' already exists in this project")
        profile = await self.repository.create(values=data.model_dump())
        return profile

    async def update(self, profile_id: UUID, data: ProfileUpdate) -> ProfileModel:
        values = data.model_dump(exclude_unset=True)
        if not values:
            return await self.get(profile_id)
        profile = await self.repository.update_by_id(id=profile_id, values=values)
        if profile is None:
            raise NotFoundError("Profile not found")
        return profile

    async def delete(self, profile_id: UUID) -> None:
        """Delete a profile that no roll is assigned to; returns 409 otherwise."""
        try:
            profile = await self.repository.delete_by_id(id=profile_id)
        except IntegrityError as error:
            if is_foreign_key_violation(error):
                raise ProfileInUseError("Profile is still assigned to rolls") from error
            raise
        if profile is None:
            raise NotFoundError("Profile not found")
