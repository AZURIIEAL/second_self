from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Self

from second_self.conversation.domain.models.diff import Diff
from second_self.conversation.domain.models.ids import RequestId
from second_self.conversation.domain.models.question import Question
from second_self.conversation.domain.models.verdict import Verdict


@dataclass(frozen=True, slots=True)
class Request:
    """The assistant waits for the developer: for permission, for a plan to be approved, or for answers."""

    id: RequestId
    title: str
    detail: str = ""
    diff: Diff | None = None
    plan: str = ""  # what it wants to do, when it was only allowed to plan
    questions: tuple[Question, ...] = ()
    can_remember: bool = False  # the same can be allowed for the rest of the chat
    verdict: Verdict = Verdict.OPEN

    @property
    def is_open(self) -> bool:
        return self.verdict is Verdict.OPEN

    def lacks(self, answers: Mapping[str, str]) -> bool:
        """Is there a question without an answer?"""
        return any(not answers.get(question.text) for question in self.questions)

    def allowed(self, answers: Mapping[str, str]) -> Self:
        answered = tuple(replace(question, picked=answers.get(question.text, "")) for question in self.questions)
        return replace(self, questions=answered, verdict=Verdict.ALLOWED)

    def refused(self) -> Self:
        return replace(self, verdict=Verdict.REFUSED)

    def withdrawn(self) -> Self:
        return replace(self, verdict=Verdict.WITHDRAWN) if self.is_open else self
