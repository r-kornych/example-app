from enum import StrEnum

from pydantic import BaseModel, Field


class FieldStatus(StrEnum):
    READ = "read"
    EMPTY = "empty"
    ILLEGIBLE = "illegible"


class FieldReading(BaseModel):
    value: str | None
    confidence: float = Field(ge=0, le=1)
    status: FieldStatus = FieldStatus.READ
    evidence: str | None = None


class Usage(BaseModel):
    provider: str
    model_id: str
    input_tokens: int = 0
    output_tokens: int = 0


class Reading(BaseModel):
    """The whole contract between a strategy and the rest of the platform."""

    page_id: str
    strategy: str
    read_hash: str
    doctype: str | None = None
    fields: dict[str, FieldReading]
    warnings: list[str] = Field(default_factory=list)
    usage: list[Usage] = Field(default_factory=list)
    trace: list[str] = Field(default_factory=list, description="Raw provider output; nothing downstream may read it")
