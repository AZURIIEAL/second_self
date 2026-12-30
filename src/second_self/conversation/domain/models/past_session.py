from dataclasses import dataclass

from second_self.conversation.domain.models.entry import Entry
from second_self.conversation.domain.models.ids import SessionId


@dataclass(frozen=True, slots=True)
class PastSession:
    """An earlier conversation, wherever it was held."""

    id: SessionId
    folder: str  # it can only go on in the folder where it began
    name: str
    entries: tuple[Entry, ...]
