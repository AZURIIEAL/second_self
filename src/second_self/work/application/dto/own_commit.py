from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OwnCommit:
    """What the developer committed while no agent was at work there."""

    project: str
    at: float  # seconds since 1970
    subject: str
