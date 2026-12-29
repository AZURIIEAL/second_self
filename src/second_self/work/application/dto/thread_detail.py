from dataclasses import dataclass

from second_self.work.application.dto.exchange import Exchange
from second_self.work.application.dto.thread_summary import ThreadSummary


@dataclass(frozen=True, slots=True)
class ThreadDetail:
    """One piece of work with everything said in it."""

    thread: ThreadSummary
    exchanges: tuple[Exchange, ...]
