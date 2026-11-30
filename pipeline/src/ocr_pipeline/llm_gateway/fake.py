import json

from ocr_pipeline.contracts import LLMRequest, LLMResponse, Usage


class EchoFieldsLLMClient:
    """Offline provider for local runs: answers every field with a placeholder and full confidence."""

    def __init__(self, field_names: tuple[str, ...] = ()) -> None:
        self.field_names = field_names

    def complete(self, request: LLMRequest) -> LLMResponse:
        answer = {field_name: {"value": f"<{field_name}>", "confidence": 1.0} for field_name in self.field_names}
        return LLMResponse(
            text=json.dumps(answer),
            stop_reason="end_turn",
            usage=Usage(provider="fake", model_id=request.model, input_tokens=0, output_tokens=0),
        )
