from collections.abc import Callable

from second_self.team.application.errors import TeamError
from second_self.team.application.post_office import PostOffice
from second_self.team.application.refusals import told
from second_self.team.domain.models.ids import MemberId, QuestionId
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.question_state import QuestionState
from second_self.team.domain.models.refusal import Refusal
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository


class DecideAnswer:
    """The developer has a say in an answer: before it goes out, instead of the agent, or afterwards."""

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        log: Log,
        post: PostOffice,
        clean: Callable[[str], tuple[str, int]],
    ) -> None:
        self._group = group
        self._members = members
        self._log = log
        self._post = post
        self._clean = clean

    def send(self, id: str, text: str) -> None:
        """What was prepared, or the developer's own words."""
        question = self._find(id)
        if not question.can_be_answered_by_hand:
            raise TeamError("This has an answer already.")
        question.answer_by_hand(self._clean(text)[0])
        self._finish(question)

    def decline(self, id: str) -> None:
        question, group = self._find(id), self._group.load()
        if group is None or not question.needs_developer:
            raise TeamError("This is over already.")
        question.refuse(Refusal.DECLINED, told(Refusal.DECLINED, group, "", ()))
        self._finish(question)

    def correct(self, id: str, text: str) -> None:
        """The answer was wrong, and this is right."""
        question = self._find(id)
        if not question.can_be_corrected:
            raise TeamError("There is no answer to correct.")
        question.correct(self._clean(text)[0])
        self._finish(question, correction=True)

    def deliver_later(self, member: str, theirs: str) -> None:
        """They were gone before the answer was there."""
        question = self._log.find_from(MemberId(member), theirs)
        if question and question.state is QuestionState.ANSWERED:
            self._post.tell(question)

    def _finish(self, question: Question, correction: bool = False) -> None:
        self._log.keep(question)
        self._post.tell(question, correction)

    def _find(self, id: str) -> Question:
        question = self._log.find(QuestionId(id))
        if question is None:
            raise TeamError("There is no such question.")
        if self._members.find(question.member) is None:
            raise TeamError(f"{question.person} is not in the group any more.")
        return question
