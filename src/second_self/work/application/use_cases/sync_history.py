from second_self.work.domain.ports.history_source import HistorySource
from second_self.work.domain.ports.turn_repository import TurnRepository


class SyncHistory:
    """Read new history into memory."""

    def __init__(self, source: HistorySource, turns: TurnRepository) -> None:
        self._source = source
        self._turns = turns

    def execute(self) -> int:
        """Returns how many messages were new."""
        new = self._turns.save(self._source.read())
        self._source.confirm()
        return new
