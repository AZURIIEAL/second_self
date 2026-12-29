from typing import Protocol

from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.mark import Mark


class MarkRepository(Protocol):
    """Keeps names, pins and finished work."""

    def save(self, thread: ThreadId, mark: Mark) -> None: ...

    def all(self) -> dict[ThreadId, Mark]: ...
