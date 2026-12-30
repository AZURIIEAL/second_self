import secrets
from collections.abc import Callable
from dataclasses import replace

from second_self.team.application.dto.admission import Admission
from second_self.team.application.dto.hello import Hello
from second_self.team.application.errors import TeamError
from second_self.team.application.newcomers import Newcomers
from second_self.team.application.own_greeting import OwnGreeting
from second_self.team.application.post_office import PostOffice
from second_self.team.application.reading_in import greeting_of
from second_self.team.application.summaries import acquaintance_of
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.models.introduction import Introduction
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.invitation_repository import InvitationRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.ports.member_repository import MemberRepository


class WelcomeNewcomer:
    """Somebody came with the code. Give them a key of their own, and introduce them to the others."""

    def __init__(
        self,
        group: GroupRepository,
        members: MemberRepository,
        invitations: InvitationRepository,
        newcomers: Newcomers,
        greeting: OwnGreeting,
        post: PostOffice,
        log: Log,
        clock: Callable[[], float],
    ) -> None:
        self._group = group
        self._members = members
        self._invitations = invitations
        self._newcomers = newcomers
        self._greeting = greeting
        self._post = post
        self._log = log
        self._clock = clock

    def execute(self, hello: Hello, address: str) -> Admission:
        group, invitation, now = self._group.load(), self._invitations.current(), self._clock()
        if group is None or invitation is None or not invitation.is_valid(now) or not self._invitations.take():
            raise TeamError("This code does not work any more.")
        theirs = greeting_of(hello)
        others = [member for member in self._members.all() if member.let_in]
        newcomer = Introduction(
            pair=_new_pair(), key=_new_key(), name=theirs.name, computer=theirs.computer, address=address, port=theirs.port
        )
        known_as = self._newcomers.add(group, newcomer).name
        self._log.note(Happening(now, HappeningKind.JOINED, known_as))
        introduced: list[Introduction] = []
        for member in others:  # each pair gets a key of its own, which is not kept here
            pair, key = _new_pair(), _new_key()
            self._post.introduce(replace(newcomer, pair=pair, key=key, name=known_as), member.id)
            introduced.append(
                Introduction(
                    pair=pair, key=key, name=member.name, computer=member.computer, address=member.address, port=member.port
                )
            )
        me = self._greeting.for_stranger(group)
        host = replace(newcomer, name=me.name, computer=me.computer, address=invitation.address, port=me.port)
        return Admission(group.name, acquaintance_of(host), tuple(map(acquaintance_of, introduced)))


def _new_pair() -> MemberId:
    return MemberId(secrets.token_hex(16))


def _new_key() -> bytes:
    return secrets.token_bytes(32)
