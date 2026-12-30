from dataclasses import dataclass

from second_self.conversation.application.dto.chat_question import ChatQuestion


@dataclass(frozen=True, slots=True)
class ChatEntry:
    """One entry of a conversation. What does not belong to its kind is left empty."""

    number: int  # its place in the conversation
    kind: str  # said, answer, step, request or note
    text: str = ""  # said, answer, note; for a request the plan to approve
    title: str = ""
    detail: str = ""
    lines: tuple[str, ...] = ()  # how a file changes; each starts with '+', '-' or a space
    added: int = 0
    removed: int = 0
    output: str = ""
    state: str = ""  # of a step, or what became of a request
    request: str = ""  # the id to answer with
    questions: tuple[ChatQuestion, ...] = ()
    can_remember: bool = False
