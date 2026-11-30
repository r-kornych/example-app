import json

import httpx
import pytest

from ocr_pipeline.adapters.processing_api import ProcessingApiError, ProcessingApiResultsSink
from ocr_pipeline.contracts import KeyedRecord, ReviewItem


class RecordingTransport(httpx.BaseTransport):
    """Answers with scripted status codes and records requests; fails loudly when the script runs out."""

    def __init__(self, status_codes: list[int]) -> None:
        self.status_codes = list(status_codes)
        self.requests: list[httpx.Request] = []

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if not self.status_codes:
            msg = "No scripted response left"
            raise AssertionError(msg)
        return httpx.Response(self.status_codes.pop(0))


def make_sink(transport: RecordingTransport) -> ProcessingApiResultsSink:
    return ProcessingApiResultsSink("http://api", "secret", backoff_seconds=0, transport=transport)


def test_sends_results_with_worker_token() -> None:
    transport = RecordingTransport([204])
    make_sink(transport).save_records(
        "run-1",
        [KeyedRecord(page_id="p1", values={"surname": "Smith"})],
        [ReviewItem(page_id="p1", field_name="surname", reason="low", confidence=0.4)],
    )
    (request,) = transport.requests
    assert request.method == "PUT"
    assert request.url.path == "/api/v1/internal/processing/runs/run-1/results"
    assert request.headers["Authorization"] == "Bearer secret"
    assert json.loads(request.content)["review_items"][0]["field_name"] == "surname"


def test_retries_unavailable_api_then_succeeds() -> None:
    transport = RecordingTransport([503, 200])
    make_sink(transport).set_run_state("run-1", "running")
    assert len(transport.requests) == 2


def test_gives_up_after_max_attempts() -> None:
    transport = RecordingTransport([503, 503, 503])
    with pytest.raises(ProcessingApiError):
        make_sink(transport).set_run_state("run-1", "running")
    assert len(transport.requests) == 3


def test_does_not_retry_client_errors() -> None:
    transport = RecordingTransport([409])
    with pytest.raises(ProcessingApiError):
        make_sink(transport).set_run_state("run-1", "delivered")
    assert len(transport.requests) == 1
