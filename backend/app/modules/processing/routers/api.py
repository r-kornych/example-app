from fastapi import APIRouter

from app.modules.processing.routers.routes import runs

router = APIRouter()

router.include_router(runs.router, prefix="/internal/processing/runs", tags=["Processing (internal)"])
