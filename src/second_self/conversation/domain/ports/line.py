from collections.abc import Mapping
from typing import Protocol

from second_self.conversation.domain.models.ids import RequestId
from second_self.conversation.domain.models.mode import Mode


class Line(Protocol):
    """An open connection to an assistant. When it is gone, the listener is told, and nothing here fails."""

    def say(self, text: str) -> None:
        """Also possible while the assistant works."""
        ...

    def stop(self) -> None: ...

    def switch(self, mode: Mode) -> None: ...

    def allow(self, id: RequestId, answers: Mapping[str, str], remember: bool) -> None:
        """`remember`: do not ask about the same again in this chat."""
        ...

    def refuse(self, id: RequestId, why: str) -> None: ...

    def close(self) -> None:
        """Returns when the assistant has ended."""
        ...
