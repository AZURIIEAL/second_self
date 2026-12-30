from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WorkTie:
    """Two pieces of work that used the same files."""

    one: str
    other: str
    strength: float
    files: tuple[str, ...]  # the ones that say the most come first
