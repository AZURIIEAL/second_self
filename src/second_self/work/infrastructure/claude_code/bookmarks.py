from collections.abc import Iterable, Mapping
from typing import Protocol

from second_self.work.infrastructure.claude_code.models.bookmark import Bookmark


class Bookmarks(Protocol):
    """Remembers what was already read, so that only news has to be read."""

    def all(self) -> Mapping[str, Bookmark]:
        """Path -> bookmark."""
        ...

    def save(self, bookmarks: Iterable[Bookmark]) -> None: ...

    def owners(self) -> Mapping[str, str]:
        """Message -> the session it is stored under. A resumed session repeats messages of another."""
        ...
