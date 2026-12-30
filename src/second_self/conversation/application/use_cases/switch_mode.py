from second_self.conversation.application.modes import mode_named
from second_self.conversation.application.open_chats import OpenChats


class SwitchMode:
    def __init__(self, chats: OpenChats) -> None:
        self._chats = chats

    def execute(self, chat: str, mode: str) -> None:
        self._chats.find(chat).switch(mode_named(mode))
