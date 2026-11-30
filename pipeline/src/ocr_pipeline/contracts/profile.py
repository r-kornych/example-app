from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class StrategyPin(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    version: str
    params: dict[str, Any] = Field(default_factory=dict)


class ProfileVersion(BaseModel):
    """Immutable profile version pinned by a run. Never resolved to 'latest'."""

    model_config = ConfigDict(frozen=True)

    profile_version_id: str
    project_id: str
    number: int
    content_hash: str
    strategy: StrategyPin
    preprocess_chain: tuple[str, ...] = ()
    prompt_base_version: str = ""
    prompt_notes: str = ""
    fields: tuple[str, ...]
    column_map: dict[str, str]
    review_confidence_threshold: float = Field(default=0.9, ge=0, le=1)
