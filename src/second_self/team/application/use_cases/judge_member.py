from collections.abc import Callable
from contextlib import suppress

from second_self.team.application.errors import TeamError
from second_self.team.application.under_way import UnderWay
from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.models.member import Member
from second_self.team.domain.ports.colleagues import Colleagues
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository
from second_self.team.domain.ports.post_box import PostBox


class JudgeMember:
    """The developer decides who may be here, whoever invited them."""

    def __init__(
        self,
        members: MemberRepository,
        box: PostBox,
        colleagues: Colleagues,
        log: Log,
        under_way: UnderWay,
        clock: Callable[[], float],
    ) -> None:
        self._members = members
        self._box = box
        self._colleagues = colleagues
        self._log = log
        self._under_way = under_way
        self._clock = clock

    def let_in(self, id: str) -> None:
        member = self._find(id)
        if not member.let_in:
            self._members.let_in(member.id)
            self._log.note(Happening(self._clock(), HappeningKind.LET_IN, member.name))

    def remove(self, id: str) -> None:
        """Their key is thrown away, so they get no answer from here any more."""
        member = self._find(id)
        self._members.remove(member.id)
        self._box.clear(member.id)
        self._under_way.stop_for(member.id)
        self._log.note(Happening(self._clock(), HappeningKind.REMOVED, member.name))
        with suppress(Unreachable):
            self._colleagues.part(member)

    def _find(self, id: str) -> Member:
        member = self._members.find(MemberId(id))
        if member is None:
            raise TeamError("They are not in the group any more.")
        return member
