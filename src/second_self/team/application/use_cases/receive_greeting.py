from collections.abc import Callable, Sequence

from second_self.team.application.dto.encounter import Encounter
from second_self.team.application.dto.hello import Hello
from second_self.team.application.errors import TeamError
from second_self.team.application.own_greeting import OwnGreeting
from second_self.team.application.post_office import PostOffice
from second_self.team.application.reading_in import greeting_of
from second_self.team.application.summaries import hello_of, post_item_of
from second_self.team.application.under_way import UnderWay
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.ids import LetterId, MemberId
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository
from second_self.team.domain.ports.post_box import PostBox


class ReceiveGreeting:
    """Somebody of the group is in touch: tell them how things are here, and give them their post."""

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        greeting: OwnGreeting,
        post: PostOffice,
        box: PostBox,
        log: Log,
        under_way: UnderWay,
        clock: Callable[[], float],
    ) -> None:
        self._group = group
        self._members = members
        self._greeting = greeting
        self._post = post
        self._box = box
        self._log = log
        self._under_way = under_way
        self._clock = clock

    def execute(self, id: str, hello: Hello, address: str) -> Encounter:
        group, member = self._group.load(), self._members.find(MemberId(id))
        if group is None or member is None:
            raise TeamError("You are not in this group.")
        self._members.refresh(member.met(greeting_of(hello), address, self._clock()))
        letters = self._post.fetch(member.id) if member.let_in else []
        return Encounter(hello_of(self._greeting.for_member(group, member)), tuple(map(post_item_of, letters)))

    def handed_over(self, id: str, letters: Sequence[str]) -> None:
        self._box.handed_over(MemberId(id), map(LetterId, letters))

    def goodbye(self, id: str) -> None:
        """They left, or do not want to be asked from here any more."""
        member = self._members.find(MemberId(id))
        if member is None:
            return
        self._members.remove(member.id)
        self._box.clear(member.id)
        self._under_way.stop_for(member.id)
        self._log.note(Happening(self._clock(), HappeningKind.REMOVED_YOU, member.name))
