from collections.abc import Callable
from typing import Final

from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.ports.invitation_repository import InvitationRepository
from second_self.team.domain.ports.member_repository import MemberRepository

INVITED: Final = "invited"  # what somebody calls themselves who only has a code


class FindKey:
    """The key somebody has to have who says that this is who they are."""

    def __init__(self, members: MemberRepository, invitations: InvitationRepository, clock: Callable[[], float]) -> None:
        self._members = members
        self._invitations = invitations
        self._clock = clock

    def execute(self, who: str) -> bytes | None:
        if who == INVITED:
            invitation = self._invitations.current()
            return invitation.secret if invitation and invitation.is_valid(self._clock()) else None
        member = self._members.find(MemberId(who))
        return member.key if member else None
