from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from typing import Final

from second_self.team.application.errors import TeamError
from second_self.team.application.under_way import UnderWay
from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.member import Member
from second_self.team.domain.ports.colleagues import Colleagues
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.invitation_repository import InvitationRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository
from second_self.team.domain.ports.post_box import PostBox

_AT_ONCE: Final = 8


class LeaveGroup:
    """Nobody can ask any more, from this moment on. The log stays."""

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        invitations: InvitationRepository,
        box: PostBox,
        colleagues: Colleagues,
        log: Log,
        under_way: UnderWay,
        clock: Callable[[], float],
    ) -> None:
        self._group = group
        self._members = members
        self._invitations = invitations
        self._box = box
        self._colleagues = colleagues
        self._log = log
        self._under_way = under_way
        self._clock = clock

    def execute(self) -> None:
        group = self._group.load()
        if group is None:
            raise TeamError("You are not in a group.")
        members = self._members.all()
        self._group.clear()
        self._invitations.take()
        for member in members:
            self._members.remove(member.id)
            self._box.clear(member.id)
        self._under_way.stop_all()
        self._log.note(Happening(self._clock(), HappeningKind.LEFT, detail=group.name))
        with ThreadPoolExecutor(_AT_ONCE) as pool:
            list(pool.map(self._part, members))

    def _part(self, member: Member) -> None:
        with suppress(Unreachable):  # they find out when they ask
            self._colleagues.part(member)
