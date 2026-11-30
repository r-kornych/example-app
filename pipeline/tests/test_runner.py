import json
import sqlite3

import pytest

from ocr_pipeline.contracts import LLMRequest
from ocr_pipeline.llm_gateway import ProviderError, RetryingLLMClient
from ocr_pipeline.registry import StrategyNotFoundError, load_strategy
from ocr_pipeline.runner.message import RunKind
from ocr_pipeline.runner.runner import RunOutcome, execute_run
from tests.conftest import PAGE_IDS, ScriptedLLMClient, answer_text, make_message, make_response


def read_results(storage) -> dict:
    return json.loads(storage.read_bytes("results/run-1/records.json"))


def test_roll_run_delivers_db3_and_routes_low_confidence_to_review(storage, make_dependencies, tmp_path) -> None:
    llm_client = ScriptedLLMClient(
        {"page_001": [make_response(answer_text(0.99))], "page_002": [make_response(answer_text(0.5))]}
    )

    outcome = execute_run(make_message(), make_dependencies(llm_client))

    assert outcome == RunOutcome.DELIVERED
    database_path = tmp_path / "projects/project-1/rolls/roll-1/runs/run-1/deliverable/roll-1.db3"
    with sqlite3.connect(database_path) as connection:
        rows = connection.execute("SELECT page_id, SURNAME, AGE FROM records ORDER BY page_id").fetchall()
    assert rows == [("page_001", "surname-value", "age-value"), ("page_002", "surname-value", "age-value")]
    review_items = read_results(storage)["review_items"]
    assert {(item["page_id"], item["field_name"]) for item in review_items} == {
        ("page_002", "surname"),
        ("page_002", "age"),
    }


def test_failed_page_blocks_delivery_and_restart_reads_only_that_page(storage, make_dependencies, tmp_path) -> None:
    failing_client = ScriptedLLMClient(
        {"page_001": [make_response(answer_text())], "page_002": [ProviderError("overloaded", retryable=False)]}
    )
    assert execute_run(make_message(), make_dependencies(failing_client)) == RunOutcome.NEEDS_ATTENTION
    assert not (tmp_path / "projects/project-1/rolls/roll-1/runs/run-1/deliverable").exists()

    recovering_client = ScriptedLLMClient({"page_001": [], "page_002": [make_response(answer_text())]})
    assert execute_run(make_message(), make_dependencies(recovering_client)) == RunOutcome.DELIVERED
    assert [request.image_key.rsplit("/", 1)[-1] for request in recovering_client.requests] == ["page_002.png"]


def test_unparsable_output_fails_the_page(storage, make_dependencies) -> None:
    llm_client = ScriptedLLMClient(
        {"page_001": [make_response(answer_text())], "page_002": [make_response("not json")]}
    )
    assert execute_run(make_message(), make_dependencies(llm_client)) == RunOutcome.NEEDS_ATTENTION


def test_max_tokens_ladder_retries_with_larger_budget(storage, make_dependencies) -> None:
    llm_client = ScriptedLLMClient(
        {
            "page_001": [make_response("{", stop_reason="max_tokens"), make_response(answer_text())],
            "page_002": [make_response(answer_text())],
        }
    )
    assert execute_run(make_message(), make_dependencies(llm_client)) == RunOutcome.DELIVERED
    page_one_budgets = [request.max_tokens for request in llm_client.requests if "page_001" in request.image_key]
    assert page_one_budgets == [2048, 4096]


def test_rekey_never_calls_the_provider(storage, make_dependencies) -> None:
    reading_client = ScriptedLLMClient({page_id: [make_response(answer_text())] for page_id in PAGE_IDS})
    execute_run(make_message(), make_dependencies(reading_client))

    silent_client = ScriptedLLMClient({page_id: [] for page_id in PAGE_IDS})
    assert execute_run(make_message(RunKind.REKEY), make_dependencies(silent_client)) == RunOutcome.DELIVERED
    assert silent_client.requests == []


def test_sample_run_completes_without_delivery(storage, make_dependencies, tmp_path) -> None:
    llm_client = ScriptedLLMClient({page_id: [make_response(answer_text())] for page_id in PAGE_IDS})
    assert execute_run(make_message(RunKind.SAMPLE), make_dependencies(llm_client)) == RunOutcome.COMPLETED
    assert not (tmp_path / "projects/project-1/rolls/roll-1/runs/run-1/deliverable").exists()


def test_strategy_pin_must_match_installed_version() -> None:
    assert load_strategy("llm_only", "0.1.0").name == "llm_only"
    with pytest.raises(StrategyNotFoundError):
        load_strategy("llm_only", "9.9.9")
    with pytest.raises(StrategyNotFoundError):
        load_strategy("unknown_strategy", "0.1.0")


def test_retrying_client_stops_after_max_attempts() -> None:
    errors = [ProviderError("busy", retryable=True) for _ in range(5)]
    scripted_client = ScriptedLLMClient({"page_001": errors})
    with pytest.raises(ProviderError):
        RetryingLLMClient(scripted_client, max_attempts=3).complete(
            LLMRequest(model="test-model", prompt="read", image_key="page_001.png", max_tokens=10)
        )
    assert len(scripted_client.requests) == 3
