"""Always-on bench worker (ECS service): consumes sample and single-page runs from the bench queue in seconds."""

import signal
from collections.abc import Callable
from threading import Event

from pydantic import ValidationError

from ocr_pipeline.adapters.ports import MessageQueue
from ocr_pipeline.launchers.dependencies import build_dependencies
from ocr_pipeline.logger import logger, setup_logging
from ocr_pipeline.runner.message import RunMessage
from ocr_pipeline.runner.runner import RunOutcome
from ocr_pipeline.settings import get_settings

RunHandler = Callable[[RunMessage], RunOutcome]


def consume(
    queue: MessageQueue,
    handle_run: RunHandler,
    stop_event: Event,
    *,
    wait_seconds: int,
    max_polls: int | None = None,
) -> None:
    """Poll until stop_event is set (SIGTERM from ECS) or max_polls is reached.

    A message is deleted only after its run reached a final state; malformed or crashed messages stay
    on the queue, are redelivered and end up in the dead-letter queue.
    """
    polls_done = 0
    while not stop_event.is_set() and (max_polls is None or polls_done < max_polls):
        polls_done += 1
        for queue_message in queue.receive(max_messages=1, wait_seconds=wait_seconds):
            try:
                message = RunMessage.model_validate_json(queue_message.body)
            except ValidationError as error:
                logger.error("Malformed bench message left for the dead-letter queue: {}", error)
                continue
            try:
                handle_run(message)
            except Exception:  # noqa: BLE001 - one crashed run must not stop the always-on worker
                logger.exception("Bench run {} crashed; message will be redelivered", message.run_id)
                continue
            queue.delete(queue_message.receipt_handle)


def main() -> None:
    from ocr_pipeline.adapters.aws import SqsQueue
    from ocr_pipeline.runner.runner import execute_run

    settings = get_settings()
    setup_logging(settings)
    if not settings.BENCH_QUEUE_URL:
        msg = "PIPELINE_BENCH_QUEUE_URL is required for the bench worker"
        raise SystemExit(msg)

    stop_event = Event()
    signal.signal(signal.SIGTERM, lambda _signal_number, _frame: stop_event.set())
    dependencies = build_dependencies(settings)
    consume(
        SqsQueue(settings.BENCH_QUEUE_URL),
        lambda message: execute_run(message, dependencies),
        stop_event,
        wait_seconds=settings.BENCH_WAIT_SECONDS,
    )


if __name__ == "__main__":
    main()
