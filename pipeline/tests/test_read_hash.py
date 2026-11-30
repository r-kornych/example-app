from ocr_pipeline.contracts import ProfileVersion, StrategyPin
from ocr_pipeline.runner.state import compute_read_hash

BASE_PROFILE = ProfileVersion(
    profile_version_id="pv-1",
    project_id="project-1",
    number=1,
    content_hash="hash-1",
    strategy=StrategyPin(name="llm_only", version="0.1.0"),
    prompt_notes="Ages may be written in pencil.",
    fields=("surname", "age"),
    column_map={"surname": "SURNAME", "age": "AGE"},
)
PARAMS = {"model": "test-model"}


def test_prompt_notes_change_forces_a_re_read() -> None:
    changed_profile = BASE_PROFILE.model_copy(update={"prompt_notes": "Ignore pencil marks."})

    assert compute_read_hash(changed_profile, PARAMS) != compute_read_hash(BASE_PROFILE, PARAMS)


def test_strategy_version_and_params_change_force_a_re_read() -> None:
    new_strategy_version = BASE_PROFILE.model_copy(update={"strategy": StrategyPin(name="llm_only", version="0.2.0")})

    assert compute_read_hash(new_strategy_version, PARAMS) != compute_read_hash(BASE_PROFILE, PARAMS)
    assert compute_read_hash(BASE_PROFILE, {"model": "other-model"}) != compute_read_hash(BASE_PROFILE, PARAMS)


def test_keying_only_change_reuses_stored_readings() -> None:
    rules_only_change = BASE_PROFILE.model_copy(
        update={"review_confidence_threshold": 0.5, "column_map": {"surname": "LAST_NAME", "age": "AGE"}}
    )

    assert compute_read_hash(rules_only_change, PARAMS) == compute_read_hash(BASE_PROFILE, PARAMS)
