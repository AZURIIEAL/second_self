from second_self.conversation.application.open_chats import OpenChats


class CloseChat:
    """Take a chat off the list, and end what it was doing. It can be continued later."""

    def __init__(self, chats: OpenChats) -> None:
        self._chats = chats

    def execute(self, chat: str) -> None:
        self._chats.close(chat)
