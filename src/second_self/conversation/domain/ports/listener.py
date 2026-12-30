from typing import Protocol

from second_self.conversation.domain.models.ids import RequestId, SessionId, StepId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.step import Step


class Listener(Protocol):
    """Hears what an assistant does, as it happens."""

    def began(self, session: SessionId) -> None: ...

    def wrote(self, text: str) -> None:
        """A piece of an answer. The whole follows in `answered`."""
        ...

    def answered(self, text: str) -> None: ...

    def step_began(self, step: Step) -> None: ...

    def step_ended(self, id: StepId, output: str, failed: bool) -> None: ...

    def asked(self, request: Request) -> None: ...

    def withdrew(self, id: RequestId) -> None: ...

    def switched(self, mode: Mode) -> None: ...

    def noted(self, text: str) -> None: ...

    def finished(self, problem: str) -> None:
        """It is the developer's turn. `problem` is empty when all went well."""
        ...

    def hung_up(self, problem: str) -> None:
        """The line is gone, and nothing more will be heard on it."""
        ...
