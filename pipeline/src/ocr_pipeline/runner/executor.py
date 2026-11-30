from ocr_pipeline.contracts import MAX_TOKENS_STOP_REASON, LLMClient, LLMRequest, LLMResponse, Plan
from ocr_pipeline.llm_gateway import ProviderError
from ocr_pipeline.logger import logger
from ocr_pipeline.runner.state import RunState

MAX_TOKENS_LADDER = (1, 2, 4)


class PlanExecutor:
    """Runs a strategy's Plan: skips pages already answered, applies the MAX_TOKENS ladder, persists responses.

    Requests are sent one by one for now; provider batch APIs plug in here without changing any strategy.
    """

    def __init__(self, llm_client: LLMClient, state: RunState) -> None:
        self.llm_client = llm_client
        self.state = state

    def execute(self, plan: Plan) -> dict[str, str]:
        """Return failure reasons by page id; successful responses are stored in the run state."""
        failures = {}
        for planned_request in plan.requests:
            if self.state.has_responses(planned_request.page_id):
                continue
            try:
                responses = self._complete_with_ladder(planned_request.request)
            except ProviderError as error:
                logger.warning("Provider failed for page {}: {}", planned_request.page_id, error)
                failures[planned_request.page_id] = f"provider error: {error}"
                continue
            self.state.save_responses(planned_request.page_id, responses)
        return failures

    def _complete_with_ladder(self, request: LLMRequest) -> list[LLMResponse]:
        responses = []
        for multiplier in MAX_TOKENS_LADDER:
            response = self.llm_client.complete(
                request.model_copy(update={"max_tokens": request.max_tokens * multiplier})
            )
            responses.append(response)
            if response.stop_reason != MAX_TOKENS_STOP_REASON:
                break
        return responses
