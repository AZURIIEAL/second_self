from typing import Protocol

from second_self.team.domain.models.invitation import Invitation


class InvitationRepository(Protocol):
    """Keeps the one invitation that is out."""

    def current(self) -> Invitation | None: ...

    def save(self, invitation: Invitation) -> None:
        """An earlier one stops working."""
        ...

    def take(self) -> bool:
        """Use it up. False when somebody else just did."""
        ...
