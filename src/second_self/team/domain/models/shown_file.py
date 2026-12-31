from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ShownFile:
    """A file of theirs with all shown work that used it."""

    path: str  # begins with the name of the project
    works: tuple[str, ...]
