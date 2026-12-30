from dataclasses import dataclass

from second_self.team.domain.models.question_state import QuestionState


@dataclass(frozen=True, slots=True)
class LateAnswer:
    """What became of a question after the other side had stopped waiting for it."""

    question: str  # what it is called in the log of who asked
    state: QuestionState
    text: str
    looked: tuple[str, ...]
    correction: bool = False  # the answer given before was wrong, and this is right
