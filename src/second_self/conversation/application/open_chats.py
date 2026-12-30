from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from typing import Final

from second_self.conversation.application.errors import ConversationError
from second_self.conversation.application.live_chat import LiveChat
from second_self.conversation.domain.models.ids import ChatId

_LINES_AT_REST: Final = 3  # each is a program that waits, and takes memory


class OpenChats:
    """The chats that are open. They live in the program, so closing the page does not end them."""

    def __init__(self) -> None:
        self._chats: dict[ChatId, LiveChat] = {}
        self._lock = Lock()

    def add(self, id: ChatId, chat: LiveChat) -> None:
        with self._lock:
            self._chats[id] = chat

    def all(self) -> list[LiveChat]:
        with self._lock:
            return list(self._chats.values())

    def find(self, id: str) -> LiveChat:
        with self._lock:
            found = self._chats.get(ChatId(id))
        if found is None:
            raise ConversationError("This chat is not open any more. You can continue it from the list.")
        return found

    def of_session(self, session: str) -> LiveChat | None:
        return next((chat for chat in self.all() if chat.session == session), None)

    def make_room(self) -> None:
        """Close the lines that were quiet the longest."""
        resting = sorted((chat for chat in self.all() if chat.rests), key=lambda chat: chat.last_at)
        for chat in resting[: max(0, len(resting) - _LINES_AT_REST)]:
            chat.rest()

    def close(self, id: str) -> None:
        self.find(id).rest()
        with self._lock:
            self._chats.pop(ChatId(id), None)

    def close_all(self) -> None:
        chats: Sequence[LiveChat] = self.all()
        if chats:
            with ThreadPoolExecutor(len(chats)) as pool:
                list(pool.map(LiveChat.rest, chats))
