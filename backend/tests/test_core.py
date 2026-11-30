import asyncio
import importlib

import pytest

from app.core import db as db_module
from app.core.settings import Settings
from app.main import create_app


class RecordingSession:
    def __init__(self) -> None:
        self.calls: list[str] = []

    async def commit(self) -> None:
        self.calls.append("commit")

    async def rollback(self) -> None:
        self.calls.append("rollback")

    async def close(self) -> None:
        self.calls.append("close")


@pytest.fixture
def recording_session(monkeypatch: pytest.MonkeyPatch) -> RecordingSession:
    session = RecordingSession()
    monkeypatch.setattr(db_module.DatabaseManager, "session_maker", lambda: session)
    return session


def test_settings_are_not_built_at_import() -> None:
    settings_module = importlib.import_module("app.core.settings")
    assert not hasattr(settings_module, "settings")


def test_session_scope_commits_on_success(recording_session: RecordingSession) -> None:
    async def run_scope() -> None:
        async with db_module.session_scope():
            pass

    asyncio.run(run_scope())
    assert recording_session.calls == ["commit", "close"]


def test_session_scope_rolls_back_on_error(recording_session: RecordingSession) -> None:
    async def run_failing_scope() -> None:
        async with db_module.session_scope():
            raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        asyncio.run(run_failing_scope())
    assert recording_session.calls == ["rollback", "close"]


def cors_middlewares(settings: Settings) -> list:
    application = create_app(settings)
    return [middleware for middleware in application.user_middleware if middleware.cls.__name__ == "CORSMiddleware"]


def test_cors_is_disabled_without_origins() -> None:
    assert cors_middlewares(Settings(CORS_ALLOWED_ORIGINS=[])) == []


def test_cors_uses_only_listed_origins() -> None:
    (middleware,) = cors_middlewares(Settings(CORS_ALLOWED_ORIGINS=["http://localhost:5173"]))
    assert middleware.kwargs["allow_origins"] == ["http://localhost:5173"]
    assert "*" not in middleware.kwargs["allow_origins"]


def test_every_final_run_state_is_reachable_and_terminal_states_have_no_exit() -> None:
    from app.modules.rolls.constants import ALLOWED_RUN_TRANSITIONS, FINISHED_RUN_STATES, RunState

    assert RunState.COMPLETED in ALLOWED_RUN_TRANSITIONS[RunState.RUNNING]
    assert set(ALLOWED_RUN_TRANSITIONS) == set(RunState)
    for state in FINISHED_RUN_STATES - {RunState.NEEDS_ATTENTION}:
        assert ALLOWED_RUN_TRANSITIONS[state] == frozenset()
