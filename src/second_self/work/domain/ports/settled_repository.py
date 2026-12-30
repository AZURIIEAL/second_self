from typing import Protocol

from second_self.work.domain.models.ids import TurnId


class SettledRepository(Protocol):
    """Keeps which questions the developer said need no answer any more."""

    def save(self, message: TurnId, settled: bool) -> None: ...

    def all(self) -> set[TurnId]: ...
