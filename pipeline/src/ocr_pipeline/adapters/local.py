import json
from pathlib import Path

from ocr_pipeline.adapters.ports import Storage
from ocr_pipeline.contracts import KeyedRecord, ProfileVersion, ReviewItem


class LocalStorage:
    """Filesystem storage with S3-like keys, for laptops and tests."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)

    def _path(self, key: str) -> Path:
        return self.root / key

    def read_bytes(self, key: str) -> bytes:
        return self._path(key).read_bytes()

    def write_bytes(self, key: str, data: bytes) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def exists(self, key: str) -> bool:
        return self._path(key).is_file()

    def list_keys(self, prefix: str) -> list[str]:
        base = self._path(prefix)
        if not base.exists():
            return []
        return sorted(str(path.relative_to(self.root)) for path in base.rglob("*") if path.is_file())


class StorageProfileSource:
    """Reads pinned profile versions from 'profiles/<id>.json' in storage."""

    def __init__(self, storage: Storage) -> None:
        self.storage = storage

    def load(self, profile_version_id: str) -> ProfileVersion:
        return ProfileVersion.model_validate_json(self.storage.read_bytes(f"profiles/{profile_version_id}.json"))


class StorageResultsSink:
    """Writes run state and records as JSON under 'results/<run_id>/'. Replaced by the Processing API client."""

    def __init__(self, storage: Storage) -> None:
        self.storage = storage

    def set_run_state(self, run_id: str, state: str, reason: str | None = None) -> None:
        payload = {"state": state, "reason": reason}
        self.storage.write_bytes(f"results/{run_id}/state.json", json.dumps(payload).encode())

    def save_records(self, run_id: str, records: list[KeyedRecord], review_items: list[ReviewItem]) -> None:
        payload = {
            "records": [record.model_dump() for record in records],
            "review_items": [item.model_dump() for item in review_items],
        }
        self.storage.write_bytes(f"results/{run_id}/records.json", json.dumps(payload).encode())
