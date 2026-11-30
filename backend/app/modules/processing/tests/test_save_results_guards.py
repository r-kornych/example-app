import asyncio
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.modules.processing.exceptions import ClosedReviewItemsWouldBeLostError, RunNotAcceptingResultsError
from app.modules.processing.schemas import RunResultsReport
from app.modules.processing.services import ProcessingService
from app.modules.rolls.schemas import RunState


class FakeRunService:
    def __init__(self, state: RunState) -> None:
        self.run = SimpleNamespace(id=uuid4(), project_id=uuid4(), state=state)

    async def get(self, _run_id):
        return self.run


class FakeReviewItemService:
    def __init__(self, signed_off_count: int) -> None:
        self.signed_off_count = signed_off_count
        self.deleted_open = False

    async def count_signed_off_for_run(self, _run_id) -> int:
        return self.signed_off_count

    async def delete_open_for_run(self, _run_id) -> None:
        self.deleted_open = True

    async def create_for_run(self, **_kwargs) -> None:
        return None


class FakeRecordService:
    async def replace_for_run(self, _run, _records) -> dict:
        return {}


def build_service(state: RunState, signed_off_count: int = 0) -> ProcessingService:
    service = ProcessingService(db=None)
    service.run_service = FakeRunService(state)
    service.review_item_service = FakeReviewItemService(signed_off_count)
    service.record_service = FakeRecordService()
    return service


EMPTY_REPORT = RunResultsReport(records=[])


@pytest.mark.parametrize("state", [state for state in RunState if state != RunState.RUNNING])
def test_results_are_refused_unless_run_is_running(state: RunState) -> None:
    service = build_service(state)
    with pytest.raises(RunNotAcceptingResultsError):
        asyncio.run(service.save_results(uuid4(), EMPTY_REPORT))
    assert service.review_item_service.deleted_open is False


def test_results_are_refused_when_reviewers_touched_the_run() -> None:
    service = build_service(RunState.RUNNING, signed_off_count=1)
    with pytest.raises(ClosedReviewItemsWouldBeLostError):
        asyncio.run(service.save_results(uuid4(), EMPTY_REPORT))
    assert service.review_item_service.deleted_open is False


def test_results_replace_only_open_items_of_a_running_run() -> None:
    service = build_service(RunState.RUNNING)
    asyncio.run(service.save_results(uuid4(), EMPTY_REPORT))
    assert service.review_item_service.deleted_open is True
