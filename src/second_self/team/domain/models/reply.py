from dataclasses import dataclass

from second_self.team.domain.models.question_state import QuestionState


@dataclass(frozen=True, slots=True)
class Reply:
    """What the other side made of a question."""

    state: QuestionState
    text: str
    looked: tuple[str, ...]
