from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.modules.rolls.constants import ALLOWED_RUN_TRANSITIONS, FINISHED_RUN_STATES, RunState
from app.modules.rolls.exceptions import InvalidRunTransitionError
from app.modules.rolls.models import RunModel
from app.modules.rolls.repositories import RunRepository
from app.modules.rolls.services.roll_service import RollService


class RunService:
    def __init__(self, db: AsyncSession) -> None:
        self.repository = RunRepository(db)
        self.roll_service = RollService(db)

    async def get(self, run_id: UUID) -> RunModel:
        run = await self.repository.get_by_id(id=run_id)
        if run is None:
            raise NotFoundError("Run not found")
        return run

    async def create_for_roll(self, roll_id: UUID) -> RunModel:
        roll = await self.roll_service.get(roll_id)
        return await self.repository.create(
            values={"project_id": roll.project_id, "roll_id": roll.id, "state": RunState.QUEUED},
        )

    async def change_state(self, run_id: UUID, new_state: RunState, reason: str | None = None) -> RunModel:
        run = await self.get(run_id)
        current_state = RunState(run.state)
        if new_state not in ALLOWED_RUN_TRANSITIONS[current_state]:
            raise InvalidRunTransitionError(f"Run cannot go from '{current_state}' to '{new_state}'")

        now = datetime.now(UTC)
        values: dict = {"state": new_state, "state_reason": reason}
        if new_state == RunState.RUNNING and run.started_at is None:
            values["started_at"] = now
        if new_state in FINISHED_RUN_STATES:
            values["finished_at"] = now
        return await self.repository.update_by_id(id=run_id, values=values)
