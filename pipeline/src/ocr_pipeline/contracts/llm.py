from typing import Protocol

from pydantic import BaseModel

from ocr_pipeline.contracts.reading import Usage

MAX_TOKENS_STOP_REASON = "max_tokens"


class LLMRequest(BaseModel):
    model: str
    prompt: str
    image_key: str | None = None
    max_tokens: int


class LLMResponse(BaseModel):
    text: str
    stop_reason: str
    usage: Usage


class LLMClient(Protocol):
    def complete(self, request: LLMRequest) -> LLMResponse: ...
