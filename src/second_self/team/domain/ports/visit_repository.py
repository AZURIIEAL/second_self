from typing import Protocol

from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.models.visit import Visit


class VisitRepository(Protocol):
    """Keeps who looked at the work of the developer. The log shows it, and nothing is removed."""

    def latest(self, member: MemberId) -> Visit | None: ...

    def keep(self, visit: Visit) -> None:
        """Add it, or write down how it is now."""
        ...
