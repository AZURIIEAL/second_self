from second_self.conversation.application.dto.chat_summary import ChatSummary
from second_self.conversation.application.open_chats import OpenChats


class SeeChats:
    """Every open chat, the latest first."""

    def __init__(self, chats: OpenChats) -> None:
        self._chats = chats

    def execute(self) -> list[ChatSummary]:
        return sorted((chat.summary() for chat in self._chats.all()), key=lambda chat: -chat.last_at)
