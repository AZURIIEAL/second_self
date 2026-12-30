from collections.abc import Callable

from second_self.team.application.errors import TeamError
from second_self.team.domain.models.group import Group
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.services.calling_names import plain_name


class StartGroup:
    """Begin a group. Nobody else is in it yet."""

    def __init__(self, group: GroupRepository, log: Log, clock: Callable[[], float], port: int) -> None:
        self._group = group
        self._log = log
        self._clock = clock
        self._port = port

    def execute(self, name: str, me: str) -> None:
        if self._group.load():
            raise TeamError("You are in a group already. Leave it first.")
        named, called = plain_name(name), plain_name(me)
        if not named or not called:
            raise TeamError("The group needs a name, and so do you.")
        self._group.save(Group(name=named, me=called, port=self._port))
        self._log.note(Happening(self._clock(), HappeningKind.STARTED, detail=named))
