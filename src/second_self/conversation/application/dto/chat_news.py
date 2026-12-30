from dataclasses import dataclass

from second_self.conversation.application.dto.chat_entry import ChatEntry
from second_self.conversation.application.dto.chat_summary import ChatSummary


@dataclass(frozen=True, slots=True)
class ChatNews:
    """What is new or different in a chat since somebody last looked."""

    chat: ChatSummary
    version: int  # pass this the next time
    entries: tuple[ChatEntry, ...]
