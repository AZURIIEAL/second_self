from dataclasses import dataclass, field
from typing import Final

from second_self.team.domain.models.answer import Answer
from second_self.team.domain.models.direction import Direction
from second_self.team.domain.models.ids import MemberId, QuestionId
from second_self.team.domain.models.question_state import QuestionState
from second_self.team.domain.models.refusal import Refusal
from second_self.team.domain.models.step import Step

_FOR_THE_DEVELOPER: Final = {QuestionState.UNSURE, QuestionState.PREPARED}
_CAN_STILL_BE_ANSWERED: Final = {*_FOR_THE_DEVELOPER, QuestionState.FAILED, QuestionState.STOPPED}


@dataclass(slots=True, kw_only=True)
class Question:
    """What one agent asked another, and what became of it. Each side keeps its own."""

    id: QuestionId
    at: float
    direction: Direction
    member: MemberId
    person: str  # what they were called then: it stays in the log when they are gone
    project: str  # the folder here, or their name for it when you are the one who asks
    text: str
    branch: str = ""
    theirs: str = ""  # what this question is called in their log
    state: QuestionState = QuestionState.WORKING
    doing: str = ""
    looked: tuple[str, ...] = ()
    answer: str = ""
    why: str = ""  # why it was refused or failed
    seconds: float = 0.0
    tokens: int = 0
    held: int = 0  # passwords and keys that were taken out of the answer
    thread: str | None = None  # the work here that the answer rests on
    by_hand: bool = False  # the developer wrote the answer
    correction: str = ""  # the answer was wrong, and this is right
    news: bool = field(default=False)  # something came in later, and no agent was told yet

    @property
    def is_open(self) -> bool:
        return self.state is QuestionState.WORKING

    @property
    def needs_developer(self) -> bool:
        return self.direction is Direction.IN and self.state in _FOR_THE_DEVELOPER

    @property
    def can_be_answered_by_hand(self) -> bool:
        return self.direction is Direction.IN and self.state in _CAN_STILL_BE_ANSWERED

    @property
    def can_be_corrected(self) -> bool:
        return self.direction is Direction.IN and self.state is QuestionState.ANSWERED

    def look(self, step: Step) -> None:
        self.doing = step.doing
        if step.looked and step.looked not in self.looked:
            self.looked = (*self.looked, step.looked)

    def refuse(self, why: Refusal, told: str) -> None:
        """`told` is what the other side hears."""
        self._close(QuestionState.REFUSED, answer=told, why=why.value)

    def settle(self, answer: Answer, at: float, first_ask_me: bool) -> None:
        """With `first_ask_me` nothing goes out yet, not even that the agent does not know."""
        known = QuestionState.ANSWERED if answer.known else QuestionState.UNSURE
        self._close(QuestionState.PREPARED if first_ask_me else known, answer=answer.text)
        self.seconds, self.tokens = at - self.at, answer.tokens
        self.thread = answer.used[0] if answer.used else None

    def stop(self) -> None:
        self._close(QuestionState.STOPPED)

    def fail(self, why: str) -> None:
        self._close(QuestionState.FAILED, why=why)

    def answer_by_hand(self, text: str) -> None:
        """An answer that is sent as it was prepared is still the agent's."""
        self.by_hand = text != self.answer
        self._close(QuestionState.ANSWERED, answer=text)

    def correct(self, text: str) -> None:
        self.correction = text

    def hear(self, state: QuestionState, text: str, looked: tuple[str, ...], why: str = "") -> None:
        """What the other side made of it."""
        self._close(state, answer=text, why=why)
        self.looked = looked

    def _close(self, state: QuestionState, answer: str = "", why: str = "") -> None:
        self.state, self.answer, self.why, self.doing = state, answer, why, ""
