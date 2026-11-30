import json

from pydantic import BaseModel, ValidationError

from ocr_pipeline.contracts import (
    Context,
    CostEstimate,
    FieldReading,
    LLMRequest,
    PageImage,
    Plan,
    PlannedRequest,
    ProfileVersion,
    Reading,
    StrategyReadError,
)


class LlmOnlyParams(BaseModel):
    model: str = "claude-sonnet-5-5"
    max_tokens: int = 2048
    input_tokens_per_page: int = 2500
    output_tokens_per_page: int = 600


class LlmOnlyStrategy:
    """Single LLM pass per page: the smallest strategy, used to prove the runner and the contract."""

    name = "llm_only"
    version = "0.1.0"
    params_schema = LlmOnlyParams

    def plan(self, pages: list[PageImage], profile: ProfileVersion, params: LlmOnlyParams) -> Plan:
        prompt = build_prompt(profile)
        return Plan(
            requests=[
                PlannedRequest(
                    page_id=page.page_id,
                    request=LLMRequest(
                        model=params.model,
                        prompt=prompt,
                        image_key=page.image_key,
                        max_tokens=params.max_tokens,
                    ),
                )
                for page in pages
            ]
        )

    def read(self, page: PageImage, profile: ProfileVersion, params: LlmOnlyParams, context: Context) -> Reading:
        responses = context.plan_responses(page.page_id)
        if not responses:
            msg = f"No provider response for page {page.page_id}"
            raise StrategyReadError(msg)
        final_response = responses[-1]
        try:
            raw_fields = json.loads(final_response.text)
            fields = {name: FieldReading.model_validate(raw_fields[name]) for name in profile.fields}
        except (json.JSONDecodeError, KeyError, TypeError, ValidationError) as error:
            msg = f"Unparsable provider output for page {page.page_id}: {error}"
            raise StrategyReadError(msg) from error

        return Reading(
            page_id=page.page_id,
            strategy=f"{self.name}@{self.version}",
            read_hash="",
            fields=fields,
            usage=[response.usage for response in responses],
            trace=[response.text for response in responses],
        )

    def estimate(self, pages_count: int, profile: ProfileVersion, params: LlmOnlyParams) -> CostEstimate:
        return CostEstimate(
            model=params.model,
            input_tokens=pages_count * params.input_tokens_per_page,
            output_tokens=pages_count * params.output_tokens_per_page,
        )


def build_prompt(profile: ProfileVersion) -> str:
    field_list = ", ".join(profile.fields)
    instructions = (
        f"Read the form on the page image. Return only JSON with these keys: {field_list}. "
        'Each value is {"value": string or null, "confidence": number from 0 to 1}.'
    )
    return f"{instructions}\n\n{profile.prompt_notes}".strip()
