from typing import Protocol

from second_self.work.domain.models.turn import Turn


class HistorySource(Protocol):
    """Somewhere the developer's past work can be read from, such as Claude Code."""

    def read(self) -> list[Turn]:
        """Every turn in the order it happened, with secrets already removed."""
        ...
