import secrets
from collections.abc import Callable

from second_self.team.application.dto.chat_seen import ChatSeen
from second_self.team.application.dto.matches_seen import MatchesSeen
from second_self.team.application.dto.sight_seen import SightSeen
from second_self.team.application.errors import TeamError
from second_self.team.application.open_work import OpenWork
from second_self.team.application.refusals import told
from second_self.team.domain.models.group import Group
from second_self.team.domain.models.ids import MemberId, VisitId
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.refusal import Refusal
from second_self.team.domain.models.rule import Rule
from second_self.team.domain.models.visit import Visit
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.member_repository import MemberRepository
from second_self.team.domain.ports.visit_repository import VisitRepository


class ShowWork:
    """Somebody of the group looks at the work of the developer. They can only look, and it is written down."""

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        visits: VisitRepository,
        work: OpenWork,
        clock: Callable[[], float],
    ) -> None:
        self._group = group
        self._members = members
        self._visits = visits
        self._work = work
        self._clock = clock

    def look(self, member: str, known: str = "", reading: bool = False) -> SightSeen:
        group, person = self._admit(member)
        sight = self._work.sight(group.shares_chats, known)
        now = self._clock()
        visit = self._visit(person, now)
        visit.stay(now, reading and group.shares_chats)
        self._visits.keep(visit)
        return sight

    def chat(self, member: str, work: str) -> ChatSeen:
        person = self._admit_reader(member)
        chat, now = self._work.chat(work), self._clock()
        visit = self._visit(person, now)
        visit.open(f"{chat.work.name}, in {chat.work.project}", now)
        self._visits.keep(visit)
        return chat

    def search(self, member: str, words: str) -> MatchesSeen:
        person, now = self._admit_reader(member), self._clock()
        visit = self._visit(person, now)
        visit.stay(now, reading=True)
        self._visits.keep(visit)
        return self._work.search(words)

    def _admit(self, member: str) -> tuple[Group, Member]:
        group, person = self._group.load(), self._members.find(MemberId(member))
        if group is None or person is None:
            raise TeamError("You are not in this group.")
        if not person.let_in:
            raise TeamError(told(Refusal.NOT_LET_IN, group, "", ()))
        if group.rule is Rule.OFF:
            raise TeamError(f"{group.me} shows nobody their work right now.")
        return group, person

    def _admit_reader(self, member: str) -> Member:
        group, person = self._admit(member)
        if not group.shares_chats:
            raise TeamError(f"{group.me} does not share chats.")
        return person

    def _visit(self, person: Member, now: float) -> Visit:
        latest = self._visits.latest(person.id)
        if latest and latest.goes_on(now):
            return latest
        return Visit(id=VisitId(secrets.token_hex(8)), member=person.id, person=person.name, at=now, seen_at=now)
