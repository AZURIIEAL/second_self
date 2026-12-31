from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DecisionSeen:
    question: str
    picked: str
    turned_down: tuple[str, ...]
