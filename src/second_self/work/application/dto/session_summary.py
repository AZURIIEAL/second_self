from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SessionSummary:
    """One earlier conversation with an agent."""

    id: str
    name: str
    project: str
    last_at: float  # seconds since 1970
    messages: int
