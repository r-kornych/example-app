from fastapi import APIRouter

from app.modules.profiles.routers.routes import profiles

router = APIRouter()

router.include_router(profiles.router, prefix="/profiles", tags=["Profiles"])
