from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class ShownWork:
    """A piece of work of somebody else, as much as they show of it."""

    id: str
    name: str
    project: str  # its name, never where it is
    layer: str
    messages: int
    last_at: float
    quiet_for: int  # messages about other work since, of those that are shown
    unfinished: bool
