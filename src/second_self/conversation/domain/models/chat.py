from collections.abc import Callable, Mapping, Sequence
from typing import Final

from second_self.conversation.domain.models.answer import Answer
from second_self.conversation.domain.models.chat_state import ChatState
from second_self.conversation.domain.models.entry import Entry
from second_self.conversation.domain.models.ids import ChatId, RequestId, SessionId, StepId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.models.note import Note
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.said import Said
from second_self.conversation.domain.models.step import Step

_NAME: Final = 80  # letters


class Chat:
    """One conversation in one project: what was said and done, and whose turn it is.

    Every change gets a number, so that somebody who looks again is told only what is new.
    """

    def __init__(
        self,
        id: ChatId,
        folder: str,
        mode: Mode,
        at: float,
        session: SessionId | None = None,
        name: str = "",
        past: Sequence[Entry] = (),
    ) -> None:
        self.id = id
        self.folder = folder
        self.mode = mode
        self.session = session
        self.name = name
        self.state = ChatState.IDLE
        self.last_at = at
        self.version = 1
        self._entries = list(past)
        self._changes = [1] * len(past)  # for each entry, the number of its latest change
        self._writing: int | None = None  # the answer that is being written right now
        self._stopping = False

    @property
    def entries(self) -> tuple[Entry, ...]:
        return tuple(self._entries)

    def news_since(self, version: int) -> list[tuple[int, Entry]]:
        """The entries that are new or different, with their place in the conversation."""
        return [(n, self._entries[n]) for n, change in enumerate(self._changes) if change > version]

    def say(self, text: str, at: float) -> None:
        if not self.name:
            line = text.strip().splitlines()[0]
            self.name = line if len(line) <= _NAME else f"{line[:_NAME].rstrip()}…"
        self._add(Said(text))
        self._become(ChatState.WAITING if self._has_open_request() else ChatState.WORKING)
        self.last_at = at

    def stop(self) -> None:
        self._stopping = self.state is not ChatState.IDLE

    def switch(self, mode: Mode) -> None:
        if mode is not self.mode:
            self.mode = mode
            self.version += 1

    def request(self, id: RequestId) -> Request | None:
        """The request with this id, if it still waits for a decision."""
        found = (entry for entry in self._entries if isinstance(entry, Request) and entry.id == id and entry.is_open)
        return next(found, None)

    def allow(self, id: RequestId, answers: Mapping[str, str]) -> None:
        self._decide(id, lambda request: request.allowed(answers))

    def refuse(self, id: RequestId) -> None:
        self._decide(id, Request.refused)

    def withdraw(self, id: RequestId) -> None:
        self._decide(id, Request.withdrawn)

    # What the assistant does.

    def began(self, session: SessionId) -> None:
        self.session = session
        if self.state is ChatState.IDLE:  # it takes up a message that came just as it finished
            self._become(ChatState.WORKING)

    def wrote(self, text: str) -> None:
        """A piece of an answer. The whole follows in `answered`."""
        if self._writing is None:
            self._add(Answer(text))
            self._writing = len(self._entries) - 1
        else:
            written = self._entries[self._writing]
            assert isinstance(written, Answer)
            self._put(self._writing, Answer(written.text + text))

    def answered(self, text: str) -> None:
        if self._writing is None:
            self._add(Answer(text))
        else:
            self._put(self._writing, Answer(text))
        self._writing = None

    def step_began(self, step: Step) -> None:
        self._writing = None
        self._add(step)

    def step_ended(self, id: StepId, output: str, failed: bool) -> None:
        for n, entry in enumerate(self._entries):
            if isinstance(entry, Step) and entry.id == id:
                # What was cut off reports a failure, but it was the developer who wanted that.
                self._put(n, entry.stopped() if self._stopping else entry.ended(output, failed))

    def asked(self, request: Request) -> None:
        self._writing = None
        self._add(request)
        self._become(ChatState.WAITING)

    def noted(self, text: str) -> None:
        self._add(Note(text))

    def finished(self, problem: str, at: float) -> None:
        """The assistant is done, or cannot go on. Nothing it was in the middle of will still end."""
        for n, entry in enumerate(self._entries):
            left = entry.stopped() if isinstance(entry, Step) else entry.withdrawn() if isinstance(entry, Request) else entry
            if left is not entry:
                self._put(n, left)
        if self._stopping:
            self._add(Note("You stopped it here."))
        elif problem and not self._just_said(problem):
            self._add(Note(problem))
        self._stopping = False
        self._writing = None
        self.last_at = at
        self._become(ChatState.IDLE)

    def _just_said(self, text: str) -> bool:
        return bool(self._entries) and self._entries[-1] == Answer(text)

    def _has_open_request(self) -> bool:
        return any(isinstance(entry, Request) and entry.is_open for entry in self._entries)

    def _decide(self, id: RequestId, decide: Callable[[Request], Request]) -> None:
        for n, entry in enumerate(self._entries):
            if isinstance(entry, Request) and entry.id == id and entry.is_open:
                self._put(n, decide(entry))
                if not self._has_open_request():
                    self._become(ChatState.WORKING)

    def _become(self, state: ChatState) -> None:
        self.state = state
        self.version += 1

    def _add(self, entry: Entry) -> None:
        self.version += 1
        self._entries.append(entry)
        self._changes.append(self.version)

    def _put(self, n: int, entry: Entry) -> None:
        self.version += 1
        self._entries[n] = entry
        self._changes[n] = self.version
