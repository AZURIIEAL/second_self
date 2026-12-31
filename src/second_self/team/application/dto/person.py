from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Person:
    """Somebody in the group."""

    id: str
    name: str
    computer: str
    online: bool
    seen_at: float  # 0 when there was no sign of them yet
    let_in: bool
    invited_by: str  # empty when it was the developer
    projects: tuple[str, ...]  # what you may ask about
    rule: str  # what their agent does with a question
    asked: int  # how often they asked you
    looking: str  # at this moment: "map" or "chat" of the developer, or empty
