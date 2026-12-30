from collections.abc import Callable

from second_self.conversation.domain.models.chat import Chat
from second_self.conversation.domain.models.ids import RequestId, SessionId, StepId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.step import Step
from second_self.conversation.domain.ports.listener import Listener


class Ear(Listener):
    """Passes what is heard on one line to its chat. A line that was replaced is not listened to any more."""

    def __init__(self, hear: Callable[["Ear", Callable[[Chat], None]], None], clock: Callable[[], float]) -> None:
        self._pass_on = hear
        self._clock = clock
        self.is_gone = False

    def began(self, session: SessionId) -> None:
        self._hear(lambda chat: chat.began(session))

    def wrote(self, text: str) -> None:
        self._hear(lambda chat: chat.wrote(text))

    def answered(self, text: str) -> None:
        self._hear(lambda chat: chat.answered(text))

    def step_began(self, step: Step) -> None:
        self._hear(lambda chat: chat.step_began(step))

    def step_ended(self, id: StepId, output: str, failed: bool) -> None:
        self._hear(lambda chat: chat.step_ended(id, output, failed))

    def asked(self, request: Request) -> None:
        self._hear(lambda chat: chat.asked(request))

    def withdrew(self, id: RequestId) -> None:
        self._hear(lambda chat: chat.withdraw(id))

    def switched(self, mode: Mode) -> None:
        self._hear(lambda chat: chat.switch(mode))

    def noted(self, text: str) -> None:
        self._hear(lambda chat: chat.noted(text))

    def finished(self, problem: str) -> None:
        self._hear(lambda chat: chat.finished(problem, self._clock()))

    def hung_up(self, problem: str) -> None:
        self.is_gone = True
        self._hear(lambda chat: chat.finished(problem, self._clock()))

    def _hear(self, change: Callable[[Chat], None]) -> None:
        self._pass_on(self, change)
