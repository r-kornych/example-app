"""Laptop entry point: run one message file against local storage, e.g. a re-key or a debug run."""

import argparse
from pathlib import Path

from ocr_pipeline.launchers.dependencies import build_dependencies
from ocr_pipeline.logger import setup_logging
from ocr_pipeline.runner.message import RunMessage
from ocr_pipeline.runner.runner import execute_run
from ocr_pipeline.settings import get_settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one pipeline message locally")
    parser.add_argument("message_file", type=Path, help="JSON file with a RunMessage")
    arguments = parser.parse_args()

    settings = get_settings()
    setup_logging(settings)
    message = RunMessage.model_validate_json(arguments.message_file.read_text())
    print(execute_run(message, build_dependencies(settings)))


if __name__ == "__main__":
    main()
