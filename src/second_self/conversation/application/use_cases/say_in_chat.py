from second_self.conversation.application.open_chats import OpenChats


class SayInChat:
    """Also possible while the assistant works: it hears it at its next step."""

    def __init__(self, chats: OpenChats) -> None:
        self._chats = chats

    def execute(self, chat: str, text: str) -> None:
        found = self._chats.find(chat)
        self._chats.make_room()
        found.say(text)
