from second_self.conversation.application.chat_maker import ChatMaker
from second_self.conversation.application.dto.chat_summary import ChatSummary
from second_self.conversation.application.errors import ConversationError
from second_self.conversation.application.modes import mode_named
from second_self.conversation.application.open_chats import OpenChats
from second_self.conversation.domain.models.ids import SessionId
from second_self.conversation.domain.ports.folders import Folders
from second_self.conversation.domain.ports.past_sessions import PastSessions


class ContinueChat:
    """Open an earlier conversation. It costs nothing until something is said in it."""

    def __init__(self, maker: ChatMaker, folders: Folders, chats: OpenChats, sessions: PastSessions) -> None:
        self._maker = maker
        self._folders = folders
        self._chats = chats
        self._sessions = sessions

    def execute(self, session: str, mode: str) -> ChatSummary:
        chat = self._chats.of_session(session)
        if chat is None:
            past = self._sessions.find(SessionId(session))
            if past is None:
                raise ConversationError("Claude Code has deleted this conversation, so it cannot go on. What was said is still in Memories.")
            folder = self._folders.find(past.folder)
            if folder is None:
                raise ConversationError(f"The folder of this conversation is gone: {past.folder}")
            chat = self._maker.make(folder, mode_named(mode), past)
        return chat.summary()
