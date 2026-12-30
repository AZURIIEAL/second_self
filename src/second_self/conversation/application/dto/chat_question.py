from dataclasses import dataclass

from second_self.conversation.application.dto.chat_option import ChatOption


@dataclass(frozen=True, slots=True)
class ChatQuestion:
    text: str
    options: tuple[ChatOption, ...]
    several: bool
    picked: str  # empty until it is answered
