import secrets
from collections.abc import Callable
from typing import Final

from second_self.team.application.errors import TeamError
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.invitation import Invitation
from second_self.team.domain.ports.group_repository import GroupRepository
from second_self.team.domain.ports.invitation_repository import InvitationRepository
from second_self.team.domain.ports.log import Log
from second_self.team.domain.services.invitation_code import SECRET

_FOR: Final = 600.0  # seconds


class InviteSomebody:
    """Make a code for one person, or take it back."""

    def __init__(
        self,
        group: GroupRepository,
        invitations: InvitationRepository,
        log: Log,
        clock: Callable[[], float],
        own_address: Callable[[], str | None],
    ) -> None:
        """`own_address` is where others on this network find this computer."""
        self._group = group
        self._invitations = invitations
        self._log = log
        self._clock = clock
        self._own_address = own_address

    def execute(self) -> None:
        group, address, now = self._group.load(), self._own_address(), self._clock()
        if group is None:
            raise TeamError("Start a group first.")
        if address is None:
            raise TeamError("This computer is not on a network, so nobody could reach it.")
        self._invitations.save(Invitation(address, group.port, secrets.token_bytes(SECRET), now + _FOR))
        self._log.note(Happening(now, HappeningKind.INVITED))

    def take_back(self) -> None:
        if self._invitations.take():
            self._log.note(Happening(self._clock(), HappeningKind.TAKEN_BACK))
