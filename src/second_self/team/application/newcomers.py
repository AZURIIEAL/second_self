from collections.abc import Callable

from second_self.team.domain.models.group import Group
from second_self.team.domain.models.introduction import Introduction
from second_self.team.domain.models.member import Member
from second_self.team.domain.ports.member_repository import MemberRepository
from second_self.team.domain.services.calling_names import free_name


class Newcomers:
    """Adds people to the group as this computer knows it."""

    def __init__(self, members: MemberRepository, clock: Callable[[], float]) -> None:
        self._members = members
        self._clock = clock

    def add(self, group: Group, who: Introduction, invited_by: str = "", let_in: bool = True) -> Member:
        taken = [group.me, *(member.name for member in self._members.all())]
        member = Member(
            id=who.pair,
            name=free_name(who.name, who.computer, taken),
            computer=who.computer,
            address=who.address,
            port=who.port,
            key=who.key,
            joined_at=self._clock(),
            invited_by=invited_by,
            let_in=let_in,
        )
        self._members.add(member)
        return member
