from collections.abc import Iterable
from typing import Protocol

from second_self.team.domain.models.ids import LetterId, MemberId
from second_self.team.domain.models.letter import Letter


class PostBox(Protocol):
    """Keeps what is meant for others until they fetch it."""

    def put(self, letter: Letter) -> None: ...

    def waiting_for(self, member: MemberId) -> list[Letter]: ...

    def handed_over(self, member: MemberId, letters: Iterable[LetterId]) -> None: ...

    def clear(self, member: MemberId) -> None: ...
