from second_self.conversation.application.chat_maker import ChatMaker
from second_self.conversation.application.dto.chat_summary import ChatSummary
from second_self.conversation.application.errors import ConversationError
from second_self.conversation.application.modes import mode_named
from second_self.conversation.application.open_chats import OpenChats
from second_self.conversation.domain.ports.folders import Folders


class StartChat:
    def __init__(self, maker: ChatMaker, folders: Folders, chats: OpenChats) -> None:
        self._maker = maker
        self._folders = folders
        self._chats = chats

    def execute(self, folder: str, mode: str, text: str) -> ChatSummary:
        found = self._folders.find(folder)
        if found is None:
            raise ConversationError(f"There is no folder {folder}.")
        chat = self._maker.make(found, mode_named(mode))
        self._chats.make_room()
        chat.say(text)
        return chat.summary()
