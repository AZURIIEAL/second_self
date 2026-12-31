from second_self.team.application.dto.chat_seen import ChatSeen
from second_self.team.application.dto.matches_seen import MatchesSeen
from second_self.team.application.dto.sight_seen import SightSeen
from second_self.team.application.errors import TeamError
from second_self.team.application.sights import chat_seen, sight_seen
from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.models.member import Member
from second_self.team.domain.ports.member_repository import MemberRepository
from second_self.team.domain.ports.showing import Showing


class LookAtColleague:
    """See the work of somebody else in the group. It is only passed on: nothing of it is kept on this computer."""

    def __init__(self, members: MemberRepository, showing: Showing) -> None:
        self._members = members
        self._showing = showing

    def look(self, person: str, known: str = "", reading: bool = False) -> SightSeen:
        member = self._find(person)
        try:
            return sight_seen(self._showing.look(member, known, reading))
        except Unreachable as error:
            raise TeamError(str(error)) from None

    def chat(self, person: str, work: str) -> ChatSeen:
        member = self._find(person)
        try:
            return chat_seen(self._showing.chat(member, work))
        except Unreachable as error:
            raise TeamError(str(error)) from None

    def search(self, person: str, words: str) -> MatchesSeen:
        member = self._find(person)
        try:
            return MatchesSeen(tuple(self._showing.search(member, words)))
        except Unreachable as error:
            raise TeamError(str(error)) from None

    def _find(self, person: str) -> Member:
        member = self._members.find(MemberId(person))
        if member is None:
            raise TeamError("This person is not in your group.")
        if not member.let_in:
            raise TeamError(f"You have not let {member.name} in yet.")
        return member
