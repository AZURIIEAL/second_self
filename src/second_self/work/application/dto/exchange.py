from dataclasses import dataclass

from second_self.work.application.dto.decision import Decision


@dataclass(frozen=True, slots=True)
class Exchange:
    """One message the developer sent, and what came of it."""

    id: str
    session: str  # the conversation it was said in
    at: float  # seconds since 1970
    asked: str
    outcome: str  # what the agent reported at the end
    changed: tuple[str, ...]  # files that got new contents
    decisions: tuple[Decision, ...]
    is_work: bool  # False for a question about past work, or a message nobody answered yet
