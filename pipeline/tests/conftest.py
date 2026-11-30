import json
from collections.abc import Callable

import pytest

from ocr_pipeline.adapters.local import LocalStorage, StorageProfileSource, StorageResultsSink
from ocr_pipeline.contracts import LLMRequest, LLMResponse, ProfileVersion, StrategyPin, Usage
from ocr_pipeline.runner.message import RunKind, RunMessage
from ocr_pipeline.runner.runner import RunnerDependencies

FIELD_NAMES = ("surname", "age")
PAGE_IDS = ("page_001", "page_002")


def answer_text(confidence: float = 0.99) -> str:
    return json.dumps({name: {"value": f"{name}-value", "confidence": confidence} for name in FIELD_NAMES})


def make_response(text: str, stop_reason: str = "end_turn") -> LLMResponse:
    return LLMResponse(text=text, stop_reason=stop_reason, usage=Usage(provider="test", model_id="test-model"))


class ScriptedLLMClient:
    """Returns scripted answers per page (taken from the image key); fails loudly when the script runs out."""

    def __init__(self, script: dict[str, list[LLMResponse | Exception]]) -> None:
        self.script = {page_id: list(answers) for page_id, answers in script.items()}
        self.requests: list[LLMRequest] = []

    def complete(self, request: LLMRequest) -> LLMResponse:
        self.requests.append(request)
        page_id = next(page_id for page_id in self.script if page_id in (request.image_key or ""))
        if not self.script[page_id]:
            msg = f"No scripted answer left for {page_id}"
            raise AssertionError(msg)
        answer = self.script[page_id].pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer


@pytest.fixture
def storage(tmp_path) -> LocalStorage:
    local_storage = LocalStorage(tmp_path)
    for page_id in PAGE_IDS:
        local_storage.write_bytes(f"client/roll-1/{page_id}.png", b"image-bytes")
    profile = ProfileVersion(
        profile_version_id="pv-1",
        project_id="project-1",
        number=1,
        content_hash="hash-1",
        strategy=StrategyPin(name="llm_only", version="0.1.0", params={"model": "test-model"}),
        preprocess_chain=("identity",),
        fields=FIELD_NAMES,
        column_map={"surname": "SURNAME", "age": "AGE"},
        review_confidence_threshold=0.9,
    )
    local_storage.write_bytes("profiles/pv-1.json", profile.model_dump_json().encode())
    return local_storage


def make_message(kind: RunKind = RunKind.ROLL) -> RunMessage:
    return RunMessage(
        run_id="run-1",
        kind=kind,
        project_id="project-1",
        roll_id="roll-1",
        profile_version_id="pv-1",
        roll_source_prefix="client/roll-1",
    )


@pytest.fixture
def make_dependencies(storage) -> Callable[[ScriptedLLMClient], RunnerDependencies]:
    def build(llm_client: ScriptedLLMClient) -> RunnerDependencies:
        return RunnerDependencies(
            storage=storage,
            profile_source=StorageProfileSource(storage),
            results_sink=StorageResultsSink(storage),
            llm_client_factory=lambda _profile: llm_client,
        )

    return build
