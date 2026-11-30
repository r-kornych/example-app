"""AWS Batch entry point: one job = one run. The EventBridge Pipe passes the queue message as RUN_MESSAGE.

Exit code 0 means the run reached a final state (delivered, completed or needs_attention).
Any crash exits non-zero so Batch retries; the retry resumes from per-page state and pays for nothing twice.
"""

import os
import sys

from ocr_pipeline.launchers.dependencies import build_dependencies
from ocr_pipeline.logger import logger, setup_logging
from ocr_pipeline.runner.message import RunMessage
from ocr_pipeline.runner.runner import execute_run
from ocr_pipeline.settings import get_settings

RUN_MESSAGE_ENV = "RUN_MESSAGE"


def read_run_message(arguments: list[str]) -> RunMessage:
    raw_message = arguments[0] if arguments else os.environ.get(RUN_MESSAGE_ENV)
    if not raw_message:
        msg = f"Pass the run message as the first argument or in {RUN_MESSAGE_ENV}"
        raise SystemExit(msg)
    return RunMessage.model_validate_json(raw_message)


def main() -> None:
    settings = get_settings()
    setup_logging(settings)
    message = read_run_message(sys.argv[1:])
    outcome = execute_run(message, build_dependencies(settings))
    logger.info("Batch job finished with {}", outcome)


if __name__ == "__main__":
    main()
