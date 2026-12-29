from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Message:
    """One thing the developer said, and where."""

    id: str
    session: str
    at: float  # seconds since 1970
    text: str
