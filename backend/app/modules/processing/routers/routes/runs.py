from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.core.db import DbSession
from app.modules.processing.dependencies import require_worker_token
from app.modules.processing.schemas import RunResultsReport, RunStateReport
from app.modules.processing.services import ProcessingService
from app.modules.rolls.schemas import RunRead

router = APIRouter(dependencies=[Depends(require_worker_token)])


@router.put("/{run_id}/state")
async def report_run_state(run_id: UUID, report: RunStateReport, db: DbSession) -> RunRead:
    """Worker reports a run state transition."""
    return await ProcessingService(db).report_state(run_id, report)


@router.put("/{run_id}/results", status_code=status.HTTP_204_NO_CONTENT)
async def report_run_results(run_id: UUID, report: RunResultsReport, db: DbSession) -> None:
    """Worker replaces the run's records and review items in one transaction."""
    await ProcessingService(db).save_results(run_id, report)
