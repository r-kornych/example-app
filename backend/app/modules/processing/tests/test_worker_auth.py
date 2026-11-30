from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.main import create_app
from app.modules.processing import dependencies
from app.modules.processing.settings import ProcessingSettings


def report_state(headers: dict[str, str]) -> int:
    client = TestClient(create_app())
    response = client.put(
        f"/api/v1/internal/processing/runs/{uuid4()}/state", json={"state": "running"}, headers=headers
    )
    return response.status_code


@pytest.fixture
def configured_token(monkeypatch: pytest.MonkeyPatch) -> str:
    token = "worker-secret"
    monkeypatch.setattr(
        dependencies, "get_processing_settings", lambda: ProcessingSettings(WORKER_TOKEN=SecretStr(token))
    )
    return token


def test_processing_api_fails_closed_without_configured_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(dependencies, "get_processing_settings", lambda: ProcessingSettings(WORKER_TOKEN=None))
    assert report_state({"Authorization": "Bearer anything"}) == 503


def test_processing_api_rejects_missing_or_wrong_token(configured_token: str) -> None:
    assert report_state({}) == 403
    assert report_state({"Authorization": "Bearer wrong"}) == 403
