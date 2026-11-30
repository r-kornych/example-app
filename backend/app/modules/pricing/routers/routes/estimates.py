from fastapi import APIRouter

from app.core.db import DbSession
from app.modules.pricing.schemas import RunEstimateRead, RunEstimateRequest
from app.modules.pricing.services import EstimateService

router = APIRouter()


@router.post("/run")
async def estimate_run(data: RunEstimateRequest, db: DbSession) -> RunEstimateRead:
    """Estimate LLM and human review cost of a run at the given moment."""
    return await EstimateService(db).estimate_run(data)
