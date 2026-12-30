import secrets
from collections.abc import Callable

from second_self.conversation.application.live_chat import LiveChat
from second_self.conversation.application.open_chats import OpenChats
from second_self.conversation.domain.models.chat import Chat
from second_self.conversation.domain.models.ids import ChatId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.models.past_session import PastSession
from second_self.conversation.domain.ports.assistant import Assistant


class ChatMaker:
    """Adds a chat to the open ones. Nothing is started until something is said in it."""

    def __init__(
        self,
        chats: OpenChats,
        assistant: Assistant,
        running: Callable[[], frozenset[str]],
        clock: Callable[[], float],
    ) -> None:
        self._chats = chats
        self._assistant = assistant
        self._running = running
        self._clock = clock

    def make(self, folder: str, mode: Mode, past: PastSession | None = None) -> LiveChat:
        id = ChatId(secrets.token_hex(4))
        at = self._clock()
        chat = Chat(id, folder, mode, at, past.id, past.name, past.entries) if past else Chat(id, folder, mode, at)
        live = LiveChat(chat, self._assistant, self._running, self._clock)
        self._chats.add(id, live)
        return live
