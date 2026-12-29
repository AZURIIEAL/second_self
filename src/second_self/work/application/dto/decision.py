from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Decision:
    """Something the developer was asked to choose, and what they picked."""

    question: str
    picked: str
    turned_down: tuple[str, ...]
