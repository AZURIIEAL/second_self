import secrets

from second_self.team.application.shared_projects import SharedProjects
from second_self.team.application.summaries import looked_outside
from second_self.team.domain.models.ids import LetterId, MemberId
from second_self.team.domain.models.introduction import Introduction
from second_self.team.domain.models.late_answer import LateAnswer
from second_self.team.domain.models.letter import Letter
from second_self.team.domain.models.question import Question
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.post_box import PostBox


class PostOffice:
    """Keeps what others should hear until they are in touch."""

    def __init__(self, box: PostBox, log: Log, projects: SharedProjects) -> None:
        self._box = box
        self._log = log
        self._projects = projects

    def tell(self, question: Question, correction: bool = False) -> None:
        """What became of their question after all."""
        text = question.correction if correction else question.answer
        about = LateAnswer(question.theirs, question.state, text, looked_outside(question), correction)
        self._box.put(Letter(_new_id(), question.member, about, question.id))

    def introduce(self, somebody: Introduction, to: MemberId) -> None:
        self._box.put(Letter(_new_id(), to, somebody))

    def fetch(self, member: MemberId) -> list[Letter]:
        """An answer of the agent about a project that was locked since stays here."""
        access = self._projects.access()
        return [
            letter
            for letter in self._box.waiting_for(member)
            if not (question := self._log.find(letter.question) if letter.question else None)
            or question.by_hand
            or access.allows(question.project)
        ]


def _new_id() -> LetterId:
    return LetterId(secrets.token_hex(8))
