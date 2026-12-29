from dataclasses import dataclass

from second_self.work.application.dto.message_summary import MessageSummary
from second_self.work.application.dto.thread_summary import ThreadSummary


@dataclass(frozen=True, slots=True)
class ThreadDetail:
    """One piece of work with everything said in it."""

    thread: ThreadSummary
    messages: tuple[MessageSummary, ...]
