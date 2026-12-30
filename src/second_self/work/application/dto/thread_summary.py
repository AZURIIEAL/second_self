from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ThreadSummary:
    """One piece of work at a glance."""

    id: str
    name: str
    project: str
    layer: str
    warmth: float  # 0 to 1
    messages: int
    last_at: float  # seconds since 1970
    quiet_for: int  # messages sent about other work since
    pinned: bool
    unfinished: bool
