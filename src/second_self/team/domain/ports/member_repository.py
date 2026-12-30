from typing import Protocol

from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.models.member import Member


class MemberRepository(Protocol):
    """Keeps the others in the group, with the key of each."""

    def all(self) -> list[Member]:
        """Who joined first comes first."""
        ...

    def find(self, id: MemberId) -> Member | None: ...

    def add(self, member: Member) -> None: ...

    def refresh(self, member: Member) -> None:
        """Write down where they are now. Whoever was removed meanwhile stays removed."""
        ...

    def let_in(self, id: MemberId) -> None: ...

    def remove(self, id: MemberId) -> None:
        """Their key goes with them."""
        ...
