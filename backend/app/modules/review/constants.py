from enum import StrEnum


class ReviewItemState(StrEnum):
    OPEN = "open"
    CLAIMED = "claimed"
    CLOSED = "closed"
