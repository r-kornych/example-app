from uuid import UUID

from fastapi_pagination import Page
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, is_foreign_key_violation
from app.modules.projects.exceptions import ProjectHasDependentDataError, ProjectNameTakenError
from app.modules.projects.filters import ProjectFilter
from app.modules.projects.models import ProjectModel
from app.modules.projects.repositories import ProjectRepository
from app.modules.projects.schemas import ProjectCreate, ProjectRead, ProjectUpdate


class ProjectService:
    def __init__(self, db: AsyncSession) -> None:
        self.repository = ProjectRepository(db)

    async def get(self, project_id: UUID) -> ProjectModel:
        project = await self.repository.get_by_id(id=project_id)
        if project is None:
            raise NotFoundError("Project not found")
        return project

    async def list_page(self, filters: ProjectFilter) -> Page[ProjectRead]:
        return await self.repository.get_paginated(filters=filters)

    async def create(self, data: ProjectCreate) -> ProjectModel:
        await self._ensure_name_is_free(data.name)
        project = await self.repository.create(values=data.model_dump())
        return project

    async def update(self, project_id: UUID, data: ProjectUpdate) -> ProjectModel:
        values = data.model_dump(exclude_unset=True)
        if not values:
            return await self.get(project_id)
        if data.name is not None:
            await self._ensure_name_is_free(data.name, exclude_project_id=project_id)
        project = await self.repository.update_by_id(id=project_id, values=values)
        if project is None:
            raise NotFoundError("Project not found")
        return project

    async def delete(self, project_id: UUID) -> None:
        """Delete an empty project; data of other modules must be removed by them first."""
        try:
            project = await self.repository.delete_by_id(id=project_id)
        except IntegrityError as error:
            if is_foreign_key_violation(error):
                raise ProjectHasDependentDataError("Project still has profiles or other data") from error
            raise
        if project is None:
            raise NotFoundError("Project not found")

    async def ensure_exists(self, project_id: UUID) -> None:
        await self.get(project_id)

    async def _ensure_name_is_free(self, name: str, *, exclude_project_id: UUID | None = None) -> None:
        filter_params = {"name": name}
        if exclude_project_id is not None:
            filter_params["id"] = ("!eq", exclude_project_id)
        if await self.repository.count_all(filter_params=filter_params):
            raise ProjectNameTakenError(f"Project '{name}' already exists")
