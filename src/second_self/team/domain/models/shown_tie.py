from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ShownTie:
    """Two pieces of their work that used the same files."""

    one: str
    other: str
    strength: float
    files: tuple[str, ...]
