from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SharedProject:
    """A project that others could ask about, unless it is locked."""

    path: str
    name: str  # what it is called outside this computer
    locked: bool
