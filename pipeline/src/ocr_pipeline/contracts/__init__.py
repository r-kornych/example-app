"""Public contract of the pipeline. Strategy packages may import only from here."""

from ocr_pipeline.contracts.context import Context
from ocr_pipeline.contracts.llm import MAX_TOKENS_STOP_REASON, LLMClient, LLMRequest, LLMResponse
from ocr_pipeline.contracts.pages import PageImage, PageRef
from ocr_pipeline.contracts.plan import Plan, PlannedRequest
from ocr_pipeline.contracts.profile import ProfileVersion, StrategyPin
from ocr_pipeline.contracts.reading import FieldReading, FieldStatus, Reading, Usage
from ocr_pipeline.contracts.records import KeyedRecord, ReviewItem
from ocr_pipeline.contracts.strategy import CostEstimate, ReadStrategy, StrategyReadError

__all__ = [
    "MAX_TOKENS_STOP_REASON",
    "Context",
    "CostEstimate",
    "FieldReading",
    "FieldStatus",
    "KeyedRecord",
    "LLMClient",
    "LLMRequest",
    "LLMResponse",
    "PageImage",
    "PageRef",
    "Plan",
    "PlannedRequest",
    "ProfileVersion",
    "ReadStrategy",
    "Reading",
    "ReviewItem",
    "StrategyPin",
    "StrategyReadError",
    "Usage",
]
