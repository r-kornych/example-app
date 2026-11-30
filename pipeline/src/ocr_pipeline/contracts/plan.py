from pydantic import BaseModel

from ocr_pipeline.contracts.llm import LLMRequest


class PlannedRequest(BaseModel):
    page_id: str
    request: LLMRequest


class Plan(BaseModel):
    """What a strategy wants sent to providers. The runner executes it: batching, retries, resume."""

    requests: list[PlannedRequest]
