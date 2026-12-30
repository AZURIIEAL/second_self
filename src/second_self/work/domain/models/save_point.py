from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SavePoint:
    """A moment at which nothing in the project was left to commit."""

    project: str
    at: float  # seconds since 1970
