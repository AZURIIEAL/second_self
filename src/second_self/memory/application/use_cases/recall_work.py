from collections.abc import Sequence

from second_self.memory.application.dto.excerpt import Excerpt
from second_self.memory.application.dto.work_in_detail import WorkInDetail
from second_self.memory.application.telling import edited, excerpt, in_brief
from second_self.work.application.dto.exchange import Exchange
from second_self.work.application.use_cases.revisit_thread import RevisitThread
from second_self.work.application.use_cases.show_thread import ShowThread
from second_self.work.application.use_cases.sync_history import SyncHistory

_ROOM = 16_000  # characters for everything together
_WHOLE = 6_000  # characters for the message that was asked for
_SIZES = (1_500, 700, 300, 0)  # characters for the outcome of each other message, as much as fits


class RecallWork:
    """Bring one piece of work back to mind, which also makes it fresh again."""

    def __init__(self, sync: SyncHistory, show: ShowThread, revisit: RevisitThread) -> None:
        self._sync = sync
        self._show = show
        self._revisit = revisit

    def execute(self, work: str) -> WorkInDetail:
        """`work` is the id of a piece of work or of a message in it. That message is told in full."""
        self._sync.execute()
        detail = self._show.execute(work)
        self._revisit.execute(detail.thread.id)
        exchanges = [exchange for exchange in detail.exchanges if exchange.is_work] or list(detail.exchanges)
        ways = ([_tell(exchange, work, size) for exchange in exchanges] for size in _SIZES)
        shown = next((told for told in ways if _length(told) <= _ROOM), None) or self._last(exchanges, work)
        return WorkInDetail(in_brief(detail.thread), tuple(shown), len(exchanges) - len(shown), edited(exchanges, 20))

    def _last(self, exchanges: Sequence[Exchange], work: str) -> list[Excerpt]:
        """Even the questions alone are too much: the message asked for, and as many of the last as fit."""
        shown = [_tell(exchange, work, 0) for exchange in exchanges]
        while len(shown) > 1 and _length(shown) > _ROOM:
            del shown[1 if shown[0].id.startswith(work.lower()) else 0]
        return shown


def _tell(exchange: Exchange, work: str, size: int) -> Excerpt:
    if exchange.id.startswith(work.lower()):
        return excerpt(exchange, _WHOLE, _WHOLE)
    return excerpt(exchange, asked=400, outcome=size)


def _length(excerpts: Sequence[Excerpt]) -> int:
    return sum(len(told.asked) + len(told.outcome) + sum(map(len, told.decided)) for told in excerpts)
