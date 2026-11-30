from typing import Protocol

from pydantic import BaseModel

from ocr_pipeline.contracts import KeyedRecord, ProfileVersion, ReviewItem


class Storage(Protocol):
    def read_bytes(self, key: str) -> bytes: ...

    def write_bytes(self, key: str, data: bytes) -> None: ...

    def exists(self, key: str) -> bool: ...

    def list_keys(self, prefix: str) -> list[str]: ...


class ProfileSource(Protocol):
    def load(self, profile_version_id: str) -> ProfileVersion: ...


class ResultsSink(Protocol):
    """Where a worker writes results. In production: the API's internal Processing endpoint, never the API's ORM."""

    def set_run_state(self, run_id: str, state: str, reason: str | None = None) -> None: ...

    def save_records(self, run_id: str, records: list[KeyedRecord], review_items: list[ReviewItem]) -> None: ...


class QueueMessage(BaseModel):
    body: str
    receipt_handle: str


class MessageQueue(Protocol):
    def receive(self, max_messages: int, wait_seconds: int) -> list[QueueMessage]: ...

    def delete(self, receipt_handle: str) -> None: ...
