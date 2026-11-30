from enum import StrEnum

DEFAULT_CURRENCY = "USD"


class HumanRole(StrEnum):
    REVIEWER = "reviewer"
    AGENT = "agent"
