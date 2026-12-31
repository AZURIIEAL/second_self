from second_self.team.application.dto.chat_seen import ChatSeen
from second_self.team.application.dto.matches_seen import MatchesSeen
from second_self.team.application.dto.sight_seen import SightSeen
from second_self.team.application.errors import TeamError
from second_self.team.application.open_work import OpenWork
from second_self.team.domain.models.rule import Rule
from second_self.team.domain.ports.group_repository import GroupRepository


class PreviewWork:
    """The developer looks at their own work the way the group sees it. It is the very same, so a lock that is missing shows."""

    def __init__(self, group: GroupRepository, work: OpenWork) -> None:
        self._group = group
        self._work = work

    def look(self, known: str = "") -> SightSeen:
        return self._work.sight(self._shares_chats(), known)

    def chat(self, work: str) -> ChatSeen:
        self._need_chats()
        return self._work.chat(work)

    def search(self, words: str) -> MatchesSeen:
        self._need_chats()
        return self._work.search(words)

    def _shares_chats(self) -> bool:
        group = self._group.load()
        if group is None:
            raise TeamError("You are not in a group, so nobody sees anything.")
        if group.rule is Rule.OFF:
            raise TeamError("Your agent answers nobody right now, and so nobody can look either.")
        return group.shares_chats

    def _need_chats(self) -> None:
        if not self._shares_chats():
            raise TeamError("You do not share chats.")
