from threading import Event

from ocr_pipeline.adapters.ports import QueueMessage
from ocr_pipeline.launchers.bench import consume
from ocr_pipeline.runner.runner import RunOutcome
from tests.conftest import make_message


class FiniteQueue:
    def __init__(self, bodies: list[str]) -> None:
        self.pending = [QueueMessage(body=body, receipt_handle=f"receipt-{index}") for index, body in enumerate(bodies)]
        self.deleted: list[str] = []

    def receive(self, max_messages: int, wait_seconds: int) -> list[QueueMessage]:
        batch, self.pending = self.pending[:max_messages], self.pending[max_messages:]
        return batch

    def delete(self, receipt_handle: str) -> None:
        self.deleted.append(receipt_handle)


def test_consume_deletes_only_finished_runs() -> None:
    good_message = make_message().model_dump_json()
    crashing_message = make_message().model_copy(update={"run_id": "crash"}).model_dump_json()
    queue = FiniteQueue([good_message, "not json", crashing_message])
    handled_run_ids = []

    def handle_run(message):
        handled_run_ids.append(message.run_id)
        if message.run_id == "crash":
            raise RuntimeError("worker crashed")
        return RunOutcome.COMPLETED

    consume(queue, handle_run, Event(), wait_seconds=0, max_polls=5)

    assert handled_run_ids == ["run-1", "crash"]
    assert queue.deleted == ["receipt-0"]


def test_consume_stops_when_stop_event_is_set() -> None:
    stop_event = Event()
    stop_event.set()
    queue = FiniteQueue([make_message().model_dump_json()])
    consume(queue, lambda _message: RunOutcome.COMPLETED, stop_event, wait_seconds=0)
    assert queue.deleted == []
