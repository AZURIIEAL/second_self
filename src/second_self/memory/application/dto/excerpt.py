from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Excerpt:
    """One thing the developer asked and what came of it, shortened to fit."""

    id: str
    at: float  # seconds since 1970
    asked: str
    outcome: str  # empty when there was no room for it
    decided: tuple[str, ...]  # what they chose when asked, as "question → picked (instead of: ...)"
