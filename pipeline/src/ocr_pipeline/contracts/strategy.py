from typing import Protocol

from pydantic import BaseModel

from ocr_pipeline.contracts.context import Context
from ocr_pipeline.contracts.pages import PageImage
from ocr_pipeline.contracts.plan import Plan
from ocr_pipeline.contracts.profile import ProfileVersion
from ocr_pipeline.contracts.reading import Reading


class CostEstimate(BaseModel):
    model: str
    input_tokens: int
    output_tokens: int


class StrategyReadError(Exception):
    """The strategy could not turn provider output into a Reading; the page fails, the run needs attention."""


class ReadStrategy(Protocol):
    name: str
    version: str
    params_schema: type[BaseModel]

    def plan(self, pages: list[PageImage], profile: ProfileVersion, params: BaseModel) -> Plan: ...

    def read(self, page: PageImage, profile: ProfileVersion, params: BaseModel, context: Context) -> Reading: ...

    def estimate(self, pages_count: int, profile: ProfileVersion, params: BaseModel) -> CostEstimate: ...
