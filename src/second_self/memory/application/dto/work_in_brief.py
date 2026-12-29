from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WorkInBrief:
    """A piece of work in one line."""

    id: str
    name: str
    project: str
    layer: str
    last_at: float  # seconds since 1970
    messages: int
    unfinished: bool
