from collections.abc import Sequence
from typing import Protocol

from second_self.team.domain.models.member import Member
from second_self.team.domain.models.shown_chat import ShownChat
from second_self.team.domain.models.sight import Sight


class Showing(Protocol):
    """What the others show of their work. Everything here raises `Unreachable` when nobody shows anything."""

    def look(self, member: Member, known: str, reading: bool) -> Sight:
        """`known` is the mark of the map that is on show already, and `reading` says that a chat is open."""
        ...

    def chat(self, member: Member, work: str) -> ShownChat: ...

    def search(self, member: Member, words: str) -> Sequence[str]:
        """The work in which something was said that has these words, the best first."""
        ...
