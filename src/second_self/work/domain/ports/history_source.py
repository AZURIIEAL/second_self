from typing import Protocol

from second_self.work.domain.models.turn import Turn


class HistorySource(Protocol):
    """Somewhere the developer's past work can be read from, such as Claude Code."""

    def read(self) -> list[Turn]:
        """Every turn that is new or may have changed, in the order it happened, without secrets."""
        ...

    def confirm(self) -> None:
        """What was read is now stored, so it need not be read again."""
        ...
