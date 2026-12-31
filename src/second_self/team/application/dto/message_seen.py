from dataclasses import dataclass

from second_self.team.application.dto.decision_seen import DecisionSeen


@dataclass(frozen=True, slots=True, kw_only=True)
class MessageSeen:
    id: str
    at: float  # seconds since 1970
    asked: str
    outcome: str
    changed: tuple[str, ...]
    decisions: tuple[DecisionSeen, ...]
