from collections.abc import Sequence
from typing import Protocol

from second_self.work.domain.models.turn import Turn


class TurnRepository(Protocol):
    """Keeps turns, even after the source they came from has deleted them."""

    def save(self, turns: Sequence[Turn]) -> int:
        """Add new turns and refresh known ones. Returns how many were new."""
        ...

    def all(self) -> list[Turn]:
        """Every turn in the order it happened."""
        ...
