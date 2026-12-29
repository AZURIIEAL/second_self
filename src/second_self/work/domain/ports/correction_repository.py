from collections.abc import Sequence
from typing import Protocol

from second_self.work.domain.models.ids import ThreadId, TurnId


class CorrectionRepository(Protocol):
    """Keeps where the developer said a turn belongs."""

    def save(self, turns: Sequence[TurnId], thread: ThreadId, at: float) -> None: ...

    def all(self) -> dict[TurnId, ThreadId]: ...
