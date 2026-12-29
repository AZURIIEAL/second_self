from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MessageSummary:
    """One message the developer sent."""

    id: str
    at: float  # seconds since 1970
    text: str
