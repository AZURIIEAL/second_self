from collections.abc import Callable
from typing import Final

from second_self.team.application.errors import TeamError
from second_self.team.application.newcomers import Newcomers
from second_self.team.application.own_greeting import OwnGreeting
from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.group import Group
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.ports.colleagues import Colleagues
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.services.calling_names import plain_name
from second_self.team.domain.services.invitation_code import read_code

_FOR: Final = 60.0


class JoinGroup:
    """Join a group with a code. Whoever is in it already may ask here from now on: that is what joining means."""

    def __init__(
        self,
        group: GroupRepository,
        newcomers: Newcomers,
        greeting: OwnGreeting,
        colleagues: Colleagues,
        log: Log,
        clock: Callable[[], float],
        port: int,
    ) -> None:
        self._group = group
        self._newcomers = newcomers
        self._greeting = greeting
        self._colleagues = colleagues
        self._log = log
        self._clock = clock
        self._port = port

    def execute(self, code: str, me: str) -> None:
        if self._group.load():
            raise TeamError("You are in a group already. Leave it first.")
        called = plain_name(me)
        if not called:
            raise TeamError("Say what the others should call you.")
        invitation = read_code(code, self._clock() + _FOR)
        if invitation is None:
            raise TeamError("This is not a whole code. Look for a letter that is missing or wrong.")
        me_there = self._greeting.for_stranger(Group(name="", me=called, port=self._port))
        try:
            welcome = self._colleagues.join(invitation, me_there)
        except Unreachable as error:
            raise TeamError(
                f"Nobody let you in at {invitation.address}. A code works once, for ten minutes. If it is a fresh one,"
                f" their Second Self has to be running, on the same network as yours. ({error})"
            ) from None
        group = Group(name=plain_name(welcome.group) or "Group", me=called, port=self._port)
        self._group.save(group)
        host = self._newcomers.add(group, welcome.host)
        for other in welcome.others:
            self._newcomers.add(group, other, invited_by=host.name)
        self._log.note(Happening(self._clock(), HappeningKind.JOINED, detail=group.name))
