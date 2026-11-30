from typing import Protocol

from ocr_pipeline.contracts.llm import LLMClient, LLMResponse


class Context(Protocol):
    """The strategy's only door to the outside. A strategy never imports a provider SDK, storage or a database."""

    def llm(self, model: str) -> LLMClient: ...

    def plan_responses(self, page_id: str) -> list[LLMResponse]: ...
