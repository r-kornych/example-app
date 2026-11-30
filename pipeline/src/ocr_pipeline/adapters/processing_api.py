import time

import httpx

from ocr_pipeline.contracts import KeyedRecord, ReviewItem
from ocr_pipeline.logger import logger

RETRYABLE_STATUS_CODES = frozenset({429, 502, 503, 504})


class ProcessingApiError(Exception):
    pass


class ProcessingApiResultsSink:
    """Writes run results through the Platform API's internal Processing endpoint; the worker never touches the DB."""

    def __init__(
        self,
        base_url: str,
        worker_token: str,
        *,
        max_attempts: int = 3,
        backoff_seconds: float = 1.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.client = httpx.Client(
            base_url=base_url.rstrip("/") + "/api/v1/internal/processing",
            headers={"Authorization": f"Bearer {worker_token}"},
            timeout=30,
            transport=transport,
        )
        self.max_attempts = max_attempts
        self.backoff_seconds = backoff_seconds

    def set_run_state(self, run_id: str, state: str, reason: str | None = None) -> None:
        self._put(f"/runs/{run_id}/state", {"state": str(state), "reason": reason})

    def save_records(self, run_id: str, records: list[KeyedRecord], review_items: list[ReviewItem]) -> None:
        payload = {
            "records": [record.model_dump() for record in records],
            "review_items": [item.model_dump() for item in review_items],
        }
        self._put(f"/runs/{run_id}/results", payload)

    def _put(self, path: str, payload: dict) -> None:
        for attempt_number in range(1, self.max_attempts + 1):
            is_last_attempt = attempt_number == self.max_attempts
            try:
                response = self.client.put(path, json=payload)
            except httpx.TransportError as error:
                if is_last_attempt:
                    raise ProcessingApiError(f"PUT {path} failed: {error}") from error
                logger.warning("PUT {} failed ({}), retrying", path, error)
            else:
                if response.status_code < 400:
                    return
                if response.status_code not in RETRYABLE_STATUS_CODES or is_last_attempt:
                    raise ProcessingApiError(f"PUT {path} returned {response.status_code}: {response.text}")
                logger.warning("PUT {} returned {}, retrying", path, response.status_code)
            time.sleep(self.backoff_seconds * attempt_number)
