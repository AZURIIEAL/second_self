from typing import Final

from second_self.conversation.application.dto.chat_news import ChatNews
from second_self.conversation.application.open_chats import OpenChats

_PATIENCE: Final = 20.0  # seconds


class FollowChat:
    """What is new in a chat. Whoever asks again and again sees the answer while it is written."""

    def __init__(self, chats: OpenChats, patience: float = _PATIENCE) -> None:
        self._chats = chats
        self._patience = patience

    def execute(self, chat: str, since: int) -> ChatNews:
        return self._chats.find(chat).news(since, self._patience)
