from fastapi import APIRouter

from app.modules.rolls.routers.routes import rolls, runs

router = APIRouter()

router.include_router(rolls.router, prefix="/rolls", tags=["Rolls"])
router.include_router(runs.router, prefix="/runs", tags=["Runs"])
