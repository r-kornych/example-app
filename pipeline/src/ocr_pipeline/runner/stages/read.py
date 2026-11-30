from ocr_pipeline.contracts import StrategyReadError
from ocr_pipeline.logger import logger
from ocr_pipeline.runner.context import RunContext
from ocr_pipeline.runner.executor import PlanExecutor
from ocr_pipeline.runner.job import RunJob


def run_read(job: RunJob) -> None:
    """Plan, execute and parse only pages without a stored reading for this strategy version and read hash."""
    pages_to_read = [page for page in job.page_images if job.state.load_reading(page.page_id) is None]
    if not pages_to_read:
        return

    plan = job.strategy.plan(pages_to_read, job.profile, job.params)
    job.failures.update(PlanExecutor(job.llm_client, job.state).execute(plan))

    context = RunContext(job.llm_client, job.state)
    strategy_key = f"{job.strategy.name}@{job.strategy.version}"
    for page in pages_to_read:
        if page.page_id in job.failures:
            continue
        try:
            reading = job.strategy.read(page, job.profile, job.params, context)
        except StrategyReadError as error:
            logger.warning("Strategy could not read page {}: {}", page.page_id, error)
            job.failures[page.page_id] = str(error)
            continue
        job.state.save_reading(reading.model_copy(update={"strategy": strategy_key, "read_hash": job.read_hash}))
