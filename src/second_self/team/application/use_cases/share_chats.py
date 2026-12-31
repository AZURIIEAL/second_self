from collections.abc import Callable
from dataclasses import replace

from second_self.team.application.errors import TeamError
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.log import Log


class ShareChats:
    """The group may read what was said in open projects, word for word. Or it may not any more."""

    def __init__(self, group: GroupRepository, log: Log, clock: Callable[[], float]) -> None:
        self._group = group
        self._log = log
        self._clock = clock

    def execute(self, shared: bool) -> None:
        group = self._group.load()
        if group is None:
            raise TeamError("You are not in a group.")
        if shared is group.shares_chats:
            return
        self._group.save(replace(group, shares_chats=shared))
        self._log.note(Happening(self._clock(), HappeningKind.CHATS_SHARED if shared else HappeningKind.CHATS_CLOSED))
