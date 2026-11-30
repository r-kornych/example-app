from enum import StrEnum

from pydantic import BaseModel


class RunKind(StrEnum):
    ROLL = "roll"
    SAMPLE = "sample"
    REKEY = "rekey"


class RunMessage(BaseModel):
    """One queue message = one run. Everything the run needs is pinned here or in the profile version."""

    run_id: str
    kind: RunKind
    project_id: str
    roll_id: str
    profile_version_id: str
    roll_source_prefix: str
    runner_image_digest: str | None = None

    @property
    def run_prefix(self) -> str:
        return f"projects/{self.project_id}/rolls/{self.roll_id}/runs/{self.run_id}"
