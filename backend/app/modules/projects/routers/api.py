from fastapi import APIRouter

from app.modules.projects.routers.routes import projects

router = APIRouter()

router.include_router(projects.router, prefix="/projects", tags=["Projects"])
