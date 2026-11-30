from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.processing.exceptions import (
    ClosedReviewItemsWouldBeLostError,
    ReviewItemForUnknownPageError,
    RunNotAcceptingResultsError,
)
from app.modules.processing.schemas import RunResultsReport, RunStateReport
from app.modules.review.schemas import ReviewItemCreate
from app.modules.review.services import ReviewItemService
from app.modules.rolls.schemas import RecordWrite, RunRead, RunState
from app.modules.rolls.services import RecordService, RunService


class ProcessingService:
    """Write surface for workers. Everything happens in the request's single transaction."""

    def __init__(self, db: AsyncSession) -> None:
        self.run_service = RunService(db)
        self.record_service = RecordService(db)
        self.review_item_service = ReviewItemService(db)

    async def report_state(self, run_id: UUID, report: RunStateReport) -> RunRead:
        return await self.run_service.change_state(run_id, report.state, report.reason)

    async def save_results(self, run_id: UUID, report: RunResultsReport) -> None:
        """Replace the run's records and open review items.

        Refused once the run is finished or a reviewer has touched any of its items: carrying reviewer
        work across a re-key (snapshot, zero-lost check) belongs to the re-key path, not to the worker write.
        """
        run = await self.run_service.get(run_id)
        if RunState(run.state) != RunState.RUNNING:
            raise RunNotAcceptingResultsError(f"Run is '{run.state}'; results are accepted only while it is running")
        if await self.review_item_service.count_signed_off_for_run(run.id):
            raise ClosedReviewItemsWouldBeLostError("Reviewers already worked on this run; use the re-key path")
        await self.review_item_service.delete_open_for_run(run.id)
        record_ids_by_page = await self.record_service.replace_for_run(
            run,
            [RecordWrite.model_validate(record.model_dump()) for record in report.records],
        )

        unknown_pages = {item.page_id for item in report.review_items} - record_ids_by_page.keys()
        if unknown_pages:
            raise ReviewItemForUnknownPageError(
                f"Review items reference pages without records: {sorted(unknown_pages)}"
            )

        await self.review_item_service.create_for_run(
            project_id=run.project_id,
            run_id=run.id,
            items=[
                ReviewItemCreate(
                    record_id=record_ids_by_page[item.page_id],
                    field_name=item.field_name,
                    reason=item.reason,
                    confidence=item.confidence,
                )
                for item in report.review_items
            ],
        )
