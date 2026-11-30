from enum import StrEnum


class RunState(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    NEEDS_ATTENTION = "needs_attention"
    DELIVERED = "delivered"
    # final state of a sample run: scored, nothing is delivered to the client
    COMPLETED = "completed"
    CANCELLED = "cancelled"


ALLOWED_RUN_TRANSITIONS: dict[RunState, frozenset[RunState]] = {
    RunState.QUEUED: frozenset({RunState.RUNNING, RunState.CANCELLED}),
    # running -> running: a redelivered worker resumes the same run
    RunState.RUNNING: frozenset(
        {RunState.RUNNING, RunState.DELIVERED, RunState.COMPLETED, RunState.NEEDS_ATTENTION, RunState.CANCELLED}
    ),
    RunState.NEEDS_ATTENTION: frozenset({RunState.RUNNING, RunState.CANCELLED}),
    RunState.DELIVERED: frozenset(),
    RunState.COMPLETED: frozenset(),
    RunState.CANCELLED: frozenset(),
}

FINISHED_RUN_STATES = frozenset({RunState.NEEDS_ATTENTION, RunState.DELIVERED, RunState.COMPLETED, RunState.CANCELLED})
