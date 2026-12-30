from second_self.conversation.application.open_chats import OpenChats


class StopChat:
    """Stop what the assistant is doing. The chat itself stays open."""

    def __init__(self, chats: OpenChats) -> None:
        self._chats = chats

    def execute(self, chat: str) -> None:
        self._chats.find(chat).stop()
