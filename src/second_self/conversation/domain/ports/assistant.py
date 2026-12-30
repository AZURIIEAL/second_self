from typing import Protocol

from second_self.conversation.domain.models.ids import SessionId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.ports.line import Line
from second_self.conversation.domain.ports.listener import Listener


class Assistant(Protocol):
    """Somebody to talk to, such as Claude Code."""

    def open(self, folder: str, mode: Mode, session: SessionId | None, copy: bool, listener: Listener) -> Line:
        """Start in this folder. With a `session` it goes on with that one, or with a copy of it."""
        ...
