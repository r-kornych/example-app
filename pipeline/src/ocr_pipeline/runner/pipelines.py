"""Which stages each kind of run executes. Stage code is shared, so a sample run measures exactly what a roll does."""

from collections.abc import Callable

from ocr_pipeline.runner.job import RunJob
from ocr_pipeline.runner.message import RunKind
from ocr_pipeline.runner.stages.deliver import run_deliver
from ocr_pipeline.runner.stages.intake import run_intake
from ocr_pipeline.runner.stages.key import run_key
from ocr_pipeline.runner.stages.preprocess import run_preprocess
from ocr_pipeline.runner.stages.read import run_read

Stage = Callable[[RunJob], None]

PIPELINES: dict[RunKind, tuple[Stage, ...]] = {
    RunKind.ROLL: (run_intake, run_preprocess, run_read, run_key, run_deliver),
    RunKind.SAMPLE: (run_intake, run_preprocess, run_read, run_key),
    RunKind.REKEY: (run_intake, run_key, run_deliver),
}
