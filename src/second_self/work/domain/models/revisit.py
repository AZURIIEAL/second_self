from dataclasses import dataclass

from second_self.work.domain.models.ids import ThreadId


@dataclass(frozen=True, slots=True)
class Revisit:
    """A moment when past work was brought back to mind without working on it."""

    thread: ThreadId
    at: float
