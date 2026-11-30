from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from ocr_pipeline.adapters.ports import ProfileSource, ResultsSink, Storage
from ocr_pipeline.contracts import LLMClient, ProfileVersion
from ocr_pipeline.logger import logger
from ocr_pipeline.registry import load_strategy
from ocr_pipeline.runner.job import RunJob
from ocr_pipeline.runner.message import RunKind, RunMessage
from ocr_pipeline.runner.pipelines import PIPELINES
from ocr_pipeline.runner.stages.preprocess import resolve_preprocess_chain
from ocr_pipeline.runner.state import RunState, compute_read_hash


class RunOutcome(StrEnum):
    DELIVERED = "delivered"
    COMPLETED = "completed"
    NEEDS_ATTENTION = "needs_attention"


@dataclass(frozen=True)
class RunnerDependencies:
    storage: Storage
    profile_source: ProfileSource
    results_sink: ResultsSink
    llm_client_factory: Callable[[ProfileVersion], LLMClient]


def build_job(message: RunMessage, dependencies: RunnerDependencies) -> RunJob:
    """Resolve everything the run needs once, at start: profile version, strategy, params, preprocess chain."""
    profile = dependencies.profile_source.load(message.profile_version_id)
    strategy = load_strategy(profile.strategy.name, profile.strategy.version)
    params = strategy.params_schema.model_validate(profile.strategy.params)
    read_hash = compute_read_hash(profile, params.model_dump())
    resolve_preprocess_chain(profile.preprocess_chain)
    strategy_key = f"{strategy.name}@{strategy.version}-{read_hash}"
    return RunJob(
        message=message,
        profile=profile,
        strategy=strategy,
        params=params,
        read_hash=read_hash,
        storage=dependencies.storage,
        results_sink=dependencies.results_sink,
        llm_client=dependencies.llm_client_factory(profile),
        state=RunState(dependencies.storage, message.run_prefix, strategy_key),
    )


def execute_run(message: RunMessage, dependencies: RunnerDependencies) -> RunOutcome:
    with logger.contextualize(run_id=message.run_id, project_id=message.project_id, roll_id=message.roll_id):
        job = build_job(message, dependencies)
        dependencies.results_sink.set_run_state(message.run_id, "running")
        for stage in PIPELINES[message.kind]:
            logger.info("Stage {} started", stage.__name__)
            stage(job)

        dependencies.results_sink.save_records(message.run_id, job.records, job.review_items)
        if job.failures:
            reason = f"{len(job.failures)} page(s) failed: " + ", ".join(sorted(job.failures))
            dependencies.results_sink.set_run_state(message.run_id, RunOutcome.NEEDS_ATTENTION, reason)
            logger.warning("Run needs attention: {}", reason)
            return RunOutcome.NEEDS_ATTENTION

        outcome = RunOutcome.COMPLETED if message.kind == RunKind.SAMPLE else RunOutcome.DELIVERED
        dependencies.results_sink.set_run_state(message.run_id, outcome)
        logger.info("Run finished: {}", outcome)
        return outcome
