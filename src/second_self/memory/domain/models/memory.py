from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Memory:
    """One thing that was asked, and what came of it."""

    id: str
    thread: str  # the piece of work it belongs to
    asked: str
    outcome: str
    places: str  # the names of the project and of the files that were changed
