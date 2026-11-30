import sys

from loguru import logger

from ocr_pipeline.settings import PipelineSettings


def setup_logging(settings: PipelineSettings) -> None:
    """JSON logs in production; every line carries the run context bound with logger.contextualize()."""
    logger.remove()
    logger.add(sys.stdout, level="DEBUG" if settings.DEBUG else "INFO", serialize=not settings.DEBUG)


__all__ = ["logger", "setup_logging"]
