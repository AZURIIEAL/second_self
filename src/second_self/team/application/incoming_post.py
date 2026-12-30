from collections.abc import Callable, Sequence
from typing import Final

from second_self.team.application.newcomers import Newcomers
from second_self.team.domain.models.direction import Direction
from second_self.team.domain.models.group import Group
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.ids import QuestionId
from second_self.team.domain.models.introduction import Introduction
from second_self.team.domain.models.late_answer import LateAnswer
from second_self.team.domain.models.letter import Letter
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.question_state import QuestionState
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository

_FINAL: Final = {QuestionState.ANSWERED, QuestionState.REFUSED}
_MOST_MEMBERS: Final = 30


class IncomingPost:
    """Takes in what others kept for the developer. The same letter can come twice."""

    def __init__(
        self,
        members: MemberRepository,
        newcomers: Newcomers,
        log: Log,
        clean: Callable[[str], tuple[str, int]],
        clock: Callable[[], float],
    ) -> None:
        self._members = members
        self._newcomers = newcomers
        self._log = log
        self._clean = clean
        self._clock = clock

    def read(self, group: Group, sender: Member, letters: Sequence[Letter]) -> None:
        for letter in letters:
            if isinstance(letter.about, LateAnswer):
                self._late_answer(sender, letter.about)
            else:
                self._introduction(group, sender, letter.about)

    def _late_answer(self, sender: Member, late: LateAnswer) -> None:
        question = self._log.find(QuestionId(late.question))
        if question is None or question.member != sender.id or question.direction is not Direction.OUT:
            return
        text = self._clean(late.text)[0]
        if late.correction:
            question.correct(text)
        elif late.state in _FINAL and question.state is not QuestionState.ANSWERED:
            question.hear(late.state, text, late.looked)
        else:
            return
        question.news = True
        self._log.keep(question)

    def _introduction(self, group: Group, sender: Member, who: Introduction) -> None:
        """Somebody else invited them. Whether they may ask here is for the developer to say."""
        known = self._members.all()
        if any(member.id == who.pair for member in known) or len(known) >= _MOST_MEMBERS:
            return
        member = self._newcomers.add(group, who, invited_by=sender.name, let_in=False)
        self._log.note(Happening(self._clock(), HappeningKind.INTRODUCED, member.name, detail=sender.name))
