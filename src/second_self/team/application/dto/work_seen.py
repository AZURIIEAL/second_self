from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class WorkSeen:
    """One piece of work, for somebody else to see."""

    id: str
    name: str
    project: str  # its name, never where it is
    layer: str
    messages: int
    last_at: float  # seconds since 1970
    quiet_for: int
    unfinished: bool
