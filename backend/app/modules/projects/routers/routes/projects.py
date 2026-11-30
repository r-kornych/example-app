from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, status
from fastapi_filter import FilterDepends
from fastapi_pagination import Page

from app.core.db import DbSession
from app.modules.projects.filters import ProjectFilter
from app.modules.projects.schemas import ProjectCreate, ProjectRead, ProjectUpdate
from app.modules.projects.services import ProjectService

router = APIRouter()


@router.get("")
async def list_projects(
    db: DbSession,
    filters: Annotated[ProjectFilter, FilterDepends(ProjectFilter)],
) -> Page[ProjectRead]:
    """List projects with filters and pagination."""
    return await ProjectService(db).list_page(filters)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_project(data: ProjectCreate, db: DbSession) -> ProjectRead:
    """Create a project with a unique name."""
    return await ProjectService(db).create(data)


@router.get("/{project_id}")
async def get_project(project_id: UUID, db: DbSession) -> ProjectRead:
    """Get one project by id."""
    return await ProjectService(db).get(project_id)


@router.patch("/{project_id}")
async def update_project(project_id: UUID, data: ProjectUpdate, db: DbSession) -> ProjectRead:
    """Partially update a project."""
    return await ProjectService(db).update(project_id, data)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: UUID, db: DbSession) -> None:
    """Delete an empty project; returns 409 while it still has profiles or other data."""
    await ProjectService(db).delete(project_id)
