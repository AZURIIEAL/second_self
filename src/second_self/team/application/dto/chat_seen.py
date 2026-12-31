from dataclasses import dataclass

from second_self.team.application.dto.message_seen import MessageSeen
from second_self.team.application.dto.work_seen import WorkSeen


@dataclass(frozen=True, slots=True)
class ChatSeen:
    """Everything said in one piece of work, for somebody else to read."""

    work: WorkSeen
    messages: tuple[MessageSeen, ...]
