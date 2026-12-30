"""An assistant that does only what a test tells it to."""

from collections.abc import Mapping

from second_self.conversation.domain.models.ids import RequestId, SessionId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.models.past_session import PastSession
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.step import Step
from second_self.conversation.domain.ports.assistant import Assistant
from second_self.conversation.domain.ports.folders import Folders
from second_self.conversation.domain.ports.line import Line
from second_self.conversation.domain.ports.listener import Listener
from second_self.conversation.domain.ports.past_sessions import PastSessions


class FakeLine(Line):
    def __init__(self, listener: Listener) -> None:
        self.claude = listener  # what the assistant does is told to this
        self.heard: list[object] = []
        self.closed = False

    def say(self, text: str) -> None:
        self.heard.append(text)

    def stop(self) -> None:
        self.heard.append("stop")

    def switch(self, mode: Mode) -> None:
        self.heard.append(mode)

    def allow(self, id: RequestId, answers: Mapping[str, str], remember: bool) -> None:
        self.heard.append((id, dict(answers), remember))

    def refuse(self, id: RequestId, why: str) -> None:
        self.heard.append((id, why))

    def close(self) -> None:
        self.closed = True
        self.claude.hung_up("Claude Code has ended.")


class FakeAssistant(Assistant):
    def __init__(self) -> None:
        self.lines: list[FakeLine] = []
        self.opened: list[tuple[str, Mode, SessionId | None, bool]] = []

    def open(self, folder: str, mode: Mode, session: SessionId | None, copy: bool, listener: Listener) -> Line:
        self.opened.append((folder, mode, session, copy))
        self.lines.append(FakeLine(listener))
        return self.lines[-1]


class AnyFolder(Folders):
    def find(self, path: str) -> str | None:
        return None if "gone" in path else path


class FixedSessions(PastSessions):
    def __init__(self, *sessions: PastSession) -> None:
        self._sessions = {session.id: session for session in sessions}

    def find(self, id: SessionId) -> PastSession | None:
        return self._sessions.get(id)


class Heard(Listener):
    """Writes down what it is told."""

    def __init__(self) -> None:
        self.all: list[tuple[object, ...]] = []

    def began(self, session: SessionId) -> None:
        self.all.append(("began", session))

    def wrote(self, text: str) -> None:
        self.all.append(("wrote", text))

    def answered(self, text: str) -> None:
        self.all.append(("answered", text))

    def step_began(self, step: Step) -> None:
        self.all.append(("step", step))

    def step_ended(self, id: str, output: str, failed: bool) -> None:
        self.all.append(("ended", id, output, failed))

    def asked(self, request: Request) -> None:
        self.all.append(("asked", request))

    def withdrew(self, id: RequestId) -> None:
        self.all.append(("withdrew", id))

    def switched(self, mode: Mode) -> None:
        self.all.append(("switched", mode))

    def noted(self, text: str) -> None:
        self.all.append(("noted", text))

    def finished(self, problem: str) -> None:
        self.all.append(("finished", problem))

    def hung_up(self, problem: str) -> None:
        self.all.append(("hung up", problem))
