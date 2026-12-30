import secrets
from collections.abc import Callable
from typing import Final

from second_self.team.application.dto.log_line import LogLine
from second_self.team.application.errors import TeamError
from second_self.team.application.summaries import line_of
from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.direction import Direction
from second_self.team.domain.models.ids import QuestionId
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.question import Question
from second_self.team.domain.ports.colleagues import Colleagues
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository
from second_self.team.domain.services.calling_names import plain_name

_LONGEST: Final = 60_000  # letters of an answer


class AskColleague:
    """Ask the agent of somebody else in the group, and wait for the answer."""

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        colleagues: Colleagues,
        log: Log,
        clean: Callable[[str], tuple[str, int]],
        clock: Callable[[], float],
    ) -> None:
        self._group = group
        self._members = members
        self._colleagues = colleagues
        self._log = log
        self._clean = clean
        self._clock = clock

    def execute(self, person: str, project: str, text: str, branch: str = "") -> LogLine:
        if self._group.load() is None:
            raise TeamError("The developer is not in a group. They can start or join one on the page, under Team.")
        member = self._find(person)
        question = Question(
            id=QuestionId(secrets.token_hex(8)),
            at=self._clock(),
            direction=Direction.OUT,
            member=member.id,
            person=member.name,
            project=plain_name(project, 80),
            text=self._clean(text)[0],
            branch=plain_name(branch, 200),
        )
        self._log.keep(question)
        try:
            reply = self._colleagues.ask(member, question)
            question.hear(reply.state, self._clean(reply.text[:_LONGEST])[0], reply.looked)
        except Unreachable as error:
            question.fail(str(error))
        except BaseException:
            question.stop()
            raise
        finally:
            question.seconds = self._clock() - question.at
            self._log.keep(question)
        return line_of(question)

    def _find(self, person: str) -> Member:
        members, wanted = self._members.all(), person.strip().lower()
        found = [m for m in members if m.name.lower() == wanted] or [m for m in members if m.name.lower().startswith(wanted)]
        if not wanted or len(found) != 1:
            names = ", ".join(member.name for member in members) or "nobody yet"
            raise TeamError(f"There is no one person called {person} in the group. In it are: {names}.")
        if not found[0].let_in:
            raise TeamError(f"The developer has not let {found[0].name} in yet. They can do that on the page, under Team.")
        return found[0]
