from datetime import datetime
from uuid import UUID

from app.core.schemas import ReadSchema
from app.modules.rolls.constants import RunState


class RunRead(ReadSchema):
    project_id: UUID
    roll_id: UUID
    state: RunState
    state_reason: str | None
    started_at: datetime | None
    finished_at: datetime | None
