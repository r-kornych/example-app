import hashlib
import json

from pydantic import TypeAdapter

from ocr_pipeline.adapters.ports import Storage
from ocr_pipeline.contracts import LLMResponse, ProfileVersion, Reading

RESPONSES_ADAPTER = TypeAdapter(list[LLMResponse])


def compute_read_hash(profile: ProfileVersion, params: dict) -> str:
    """Hash of every input that changes what a provider reads. Keying rules are left out on purpose,
    so a rules-only change re-keys stored readings instead of paying for a re-read."""
    read_inputs = {
        "strategy": profile.strategy.name,
        "strategy_version": profile.strategy.version,
        "params": params,
        "preprocess_chain": profile.preprocess_chain,
        "prompt_base_version": profile.prompt_base_version,
        "prompt_notes": profile.prompt_notes,
        "fields": profile.fields,
    }
    return hashlib.sha256(json.dumps(read_inputs, sort_keys=True).encode()).hexdigest()[:16]


class RunState:
    """Per-page step state in the run prefix. Keys include strategy@version and the read hash, so resume is exact."""

    def __init__(self, storage: Storage, run_prefix: str, strategy_key: str) -> None:
        self.storage = storage
        self.run_prefix = run_prefix
        self.strategy_key = strategy_key

    def _key(self, kind: str, page_id: str) -> str:
        return f"{self.run_prefix}/{kind}/{page_id}/{self.strategy_key}.json"

    def has_responses(self, page_id: str) -> bool:
        return self.storage.exists(self._key("responses", page_id))

    def load_responses(self, page_id: str) -> list[LLMResponse]:
        key = self._key("responses", page_id)
        if not self.storage.exists(key):
            return []
        return RESPONSES_ADAPTER.validate_json(self.storage.read_bytes(key))

    def save_responses(self, page_id: str, responses: list[LLMResponse]) -> None:
        self.storage.write_bytes(self._key("responses", page_id), RESPONSES_ADAPTER.dump_json(responses))

    def load_reading(self, page_id: str) -> Reading | None:
        key = self._key("readings", page_id)
        if not self.storage.exists(key):
            return None
        return Reading.model_validate_json(self.storage.read_bytes(key))

    def save_reading(self, reading: Reading) -> None:
        self.storage.write_bytes(self._key("readings", reading.page_id), reading.model_dump_json().encode())
