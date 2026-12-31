from collections.abc import Sequence
from typing import Protocol

from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.ids import MemberId, QuestionId
from second_self.team.domain.models.log_search import LogSearch
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.visit import Visit


class Log(Protocol):
    """Everything between the agents of the group. Nothing is ever removed from it."""

    def keep(self, question: Question) -> None:
        """Add it, or write down how it is now."""
        ...

    def note(self, happening: Happening) -> None: ...

    def find(self, id: QuestionId) -> Question | None: ...

    def find_from(self, member: MemberId, theirs: str) -> Question | None:
        """By what it is called in the log of who asked."""
        ...

    def give_up(self, question: Question) -> None:
        """Write down that it came to nothing, unless it was finished meanwhile."""
        ...

    def lines(self, search: LogSearch) -> Sequence[Question | Happening | Visit]:
        """The latest first."""
        ...

    def unfinished(self) -> list[Question]:
        """Questions that are being worked on, or that wait for the developer. The latest first."""
        ...

    def news(self) -> list[Question]:
        """Questions of yours to which something came in later."""
        ...

    def answered_since(self, member: MemberId, moment: float) -> int:
        """How many questions of theirs were taken on."""
        ...

    def asked(self) -> dict[MemberId, int]:
        """How often each of them asked."""
        ...
