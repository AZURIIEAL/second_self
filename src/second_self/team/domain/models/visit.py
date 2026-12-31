from dataclasses import dataclass
from typing import Final

from second_self.team.domain.models.ids import MemberId, VisitId

_SAME_VISIT: Final = 600.0  # seconds: who was away for longer comes again
_STILL_THERE: Final = 12.0  # seconds: a page that is open looks every few of them


@dataclass(slots=True, kw_only=True)
class Visit:
    """Somebody of the group looks around in the work of the developer."""

    id: VisitId
    member: MemberId
    person: str
    at: float  # when they came
    seen_at: float
    reading: bool = False  # a chat, and not only the map
    chats: tuple[str, ...] = ()  # what they opened, in the order they did

    def goes_on(self, now: float) -> bool:
        return now - self.seen_at < _SAME_VISIT

    def is_there(self, now: float) -> bool:
        return now - self.seen_at < _STILL_THERE

    def stay(self, now: float, reading: bool) -> None:
        self.seen_at = now
        self.reading = reading

    def open(self, chat: str, now: float) -> None:
        self.stay(now, reading=True)
        if chat not in self.chats:
            self.chats = (*self.chats, chat)
