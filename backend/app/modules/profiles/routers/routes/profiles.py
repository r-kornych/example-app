from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, status
from fastapi_filter import FilterDepends
from fastapi_pagination import Page

from app.core.db import DbSession
from app.modules.profiles.filters import ProfileFilter
from app.modules.profiles.schemas import ProfileCreate, ProfileRead, ProfileUpdate
from app.modules.profiles.services import ProfileService

router = APIRouter()


@router.get("")
async def list_profiles(
    db: DbSession,
    filters: Annotated[ProfileFilter, FilterDepends(ProfileFilter)],
) -> Page[ProfileRead]:
    """List OCR profiles with filters and pagination."""
    return await ProfileService(db).list_page(filters)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_profile(data: ProfileCreate, db: DbSession) -> ProfileRead:
    """Create an OCR profile inside a project."""
    return await ProfileService(db).create(data)


@router.get("/{profile_id}")
async def get_profile(profile_id: UUID, db: DbSession) -> ProfileRead:
    """Get one OCR profile by id."""
    return await ProfileService(db).get(profile_id)


@router.patch("/{profile_id}")
async def update_profile(profile_id: UUID, data: ProfileUpdate, db: DbSession) -> ProfileRead:
    """Partially update an OCR profile."""
    return await ProfileService(db).update(profile_id, data)


@router.delete("/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profile(profile_id: UUID, db: DbSession) -> None:
    """Delete an OCR profile."""
    await ProfileService(db).delete(profile_id)
