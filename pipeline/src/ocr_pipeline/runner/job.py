from dataclasses import dataclass, field

from pydantic import BaseModel

from ocr_pipeline.adapters.ports import ResultsSink, Storage
from ocr_pipeline.contracts import KeyedRecord, LLMClient, PageImage, PageRef, ProfileVersion, ReadStrategy, ReviewItem
from ocr_pipeline.runner.message import RunMessage
from ocr_pipeline.runner.state import RunState


@dataclass
class RunJob:
    """Everything resolved at run start plus what the stages produce. Stages read and fill it in order."""

    message: RunMessage
    profile: ProfileVersion
    strategy: ReadStrategy
    params: BaseModel
    read_hash: str
    storage: Storage
    results_sink: ResultsSink
    llm_client: LLMClient
    state: RunState
    page_refs: list[PageRef] = field(default_factory=list)
    page_images: list[PageImage] = field(default_factory=list)
    records: list[KeyedRecord] = field(default_factory=list)
    review_items: list[ReviewItem] = field(default_factory=list)
    failures: dict[str, str] = field(default_factory=dict)
    delivered_key: str | None = None
