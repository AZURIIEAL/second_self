from second_self.conversation.application.open_chats import OpenChats


class EndChats:
    """Close every line, so that nothing goes on working when the program ends."""

    def __init__(self, chats: OpenChats) -> None:
        self._chats = chats

    def execute(self) -> None:
        self._chats.close_all()
