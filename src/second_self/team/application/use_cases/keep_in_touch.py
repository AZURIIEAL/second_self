from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Final

from second_self.team.application.incoming_post import IncomingPost
from second_self.team.application.own_greeting import OwnGreeting
from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.meeting import Meeting
from second_self.team.domain.models.member import Member
from second_self.team.domain.ports.colleagues import Colleagues
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.member_repository import MemberRepository

_AT_ONCE: Final = 8


class KeepInTouch:
    """Greet everybody: who is there, what is open there, and is there post?"""

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        greeting: OwnGreeting,
        colleagues: Colleagues,
        post: IncomingPost,
        clock: Callable[[], float],
    ) -> None:
        self._group = group
        self._members = members
        self._greeting = greeting
        self._colleagues = colleagues
        self._post = post
        self._clock = clock

    def execute(self) -> None:
        group, members = self._group.load(), self._members.all()
        if group is None or not members:
            return
        greetings = [self._greeting.for_member(group, member) for member in members]
        with ThreadPoolExecutor(_AT_ONCE) as pool:
            meetings = list(pool.map(self._greet, members, greetings))
        for member, meeting in zip(members, meetings):
            if meeting is None or self._members.find(member.id) is None:
                continue
            self._members.refresh(member.met(meeting.greeting, "", self._clock()))
            self._post.read(group, member, meeting.letters)
            if meeting.letters:
                self._confirm(member, meeting)

    def _greet(self, member: Member, me: Greeting) -> Meeting | None:
        try:
            return self._colleagues.greet(member, me)
        except Unreachable:
            return None

    def _confirm(self, member: Member, meeting: Meeting) -> None:
        try:
            self._colleagues.received(member, [letter.id for letter in meeting.letters])
        except Unreachable:
            return  # they send the same letters again, which does no harm
