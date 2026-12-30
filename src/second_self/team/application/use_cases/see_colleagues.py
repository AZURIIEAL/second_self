from collections.abc import Callable

from second_self.team.application.dto.colleagues_view import ColleaguesView
from second_self.team.application.errors import TeamError
from second_self.team.application.summaries import line_of, person_of
from second_self.team.application.use_cases.keep_in_touch import KeepInTouch
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository


class SeeColleagues:
    """Who can be asked, for an agent, with what came in since. It is in touch with everybody first."""

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        log: Log,
        keep_in_touch: KeepInTouch,
        clock: Callable[[], float],
    ) -> None:
        self._group = group
        self._members = members
        self._log = log
        self._keep_in_touch = keep_in_touch
        self._clock = clock

    def execute(self) -> ColleaguesView:
        if self._group.load() is None:
            raise TeamError("The developer is not in a group. They can start or join one on the page, under Team.")
        self._keep_in_touch.execute()
        view = self.glance()
        for question in self._log.news():
            question.news = False
            self._log.keep(question)
        return view

    def glance(self) -> ColleaguesView:
        """The same without asking anybody, and without counting the news as told."""
        group, now = self._group.load(), self._clock()
        people = [person_of(member, now, 0) for member in self._members.all() if member.let_in] if group else []
        return ColleaguesView(group.name if group else "", tuple(people), tuple(map(line_of, self._log.news())))
