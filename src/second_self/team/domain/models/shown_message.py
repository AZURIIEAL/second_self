from dataclasses import dataclass

from second_self.team.domain.models.shown_decision import ShownDecision


@dataclass(frozen=True, slots=True, kw_only=True)
class ShownMessage:
    """One thing they said to an agent, and what came of it."""

    id: str
    at: float
    asked: str
    outcome: str
    changed: tuple[str, ...]
    decisions: tuple[ShownDecision, ...]
