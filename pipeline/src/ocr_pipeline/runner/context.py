from ocr_pipeline.contracts import LLMClient, LLMResponse
from ocr_pipeline.runner.state import RunState


class RunContext:
    def __init__(self, llm_client: LLMClient, state: RunState) -> None:
        self.llm_client = llm_client
        self.state = state

    def llm(self, model: str) -> LLMClient:
        return self.llm_client

    def plan_responses(self, page_id: str) -> list[LLMResponse]:
        return self.state.load_responses(page_id)
