from collections.abc import Callable, Mapping
from threading import Condition

from second_self.conversation.application.dto.chat_news import ChatNews
from second_self.conversation.application.dto.chat_summary import ChatSummary
from second_self.conversation.application.ear import Ear
from second_self.conversation.application.errors import ConversationError
from second_self.conversation.application.summaries import news_of, summarise_chat
from second_self.conversation.domain.models.chat import Chat
from second_self.conversation.domain.models.chat_state import ChatState
from second_self.conversation.domain.models.ids import RequestId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.ports.assistant import Assistant
from second_self.conversation.domain.ports.line import Line

_COPY = "This conversation is open somewhere else too, so here it goes on as a copy."


class LiveChat:
    """A chat, and the line it uses. The line is opened when something is said, and may be closed in between.

    Several threads use this at once: one hears the assistant, others serve the page. Everything
    that touches the chat happens inside `_changed`. Nothing that takes long does.
    """

    def __init__(
        self,
        chat: Chat,
        assistant: Assistant,
        running: Callable[[], frozenset[str]],
        clock: Callable[[], float],
    ) -> None:
        """`running` are the sessions that are open on this machine, here or elsewhere."""
        self._chat = chat
        self._assistant = assistant
        self._running = running
        self._clock = clock
        self._changed = Condition()
        self._line: Line | None = None
        self._ear: Ear | None = None

    @property
    def session(self) -> str | None:
        return self._chat.session

    @property
    def rests(self) -> bool:
        """Is there a line that nobody needs right now?"""
        return self._line is not None and self._chat.state is ChatState.IDLE

    @property
    def last_at(self) -> float:
        return self._chat.last_at

    def summary(self) -> ChatSummary:
        with self._changed:
            return summarise_chat(self._chat)

    def news(self, since: int, wait: float) -> ChatNews:
        """What changed after `since`. When nothing did, this waits a while for something to happen."""
        with self._changed:
            self._changed.wait_for(lambda: self._chat.version != since, wait)
            return news_of(self._chat, since)

    def say(self, text: str) -> None:
        with self._changed:
            line = self._line or self._open()
            self._chat.say(text, self._clock())
            self._changed.notify_all()
        line.say(text)

    def stop(self) -> None:
        with self._changed:
            self._chat.stop()
            line = self._line
        if line:
            line.stop()

    def switch(self, mode: Mode) -> None:
        with self._changed:
            self._chat.switch(mode)
            self._changed.notify_all()
            line = self._line
        if line:
            line.switch(mode)

    def allow(self, id: RequestId, answers: Mapping[str, str], remember: bool) -> None:
        with self._changed:
            request = self._chat.request(id)
            if request is None or self._line is None:
                raise ConversationError("This was decided already.")
            if request.lacks(answers):
                raise ConversationError("Answer every question first.")
            self._chat.allow(id, answers)
            self._changed.notify_all()
            line = self._line
        line.allow(id, answers, remember)

    def refuse(self, id: RequestId, why: str) -> None:
        with self._changed:
            if self._chat.request(id) is None or self._line is None:
                raise ConversationError("This was decided already.")
            self._chat.refuse(id)
            self._changed.notify_all()
            line = self._line
        line.refuse(id, why)

    def rest(self) -> None:
        """Close the line. The next message opens another one, which goes on where this one was."""
        with self._changed:
            line, self._line, self._ear = self._line, None, None
        if line:  # closing waits for the assistant, so nobody else may have to wait for that
            line.close()

    def _open(self) -> Line:
        session = self._chat.session
        copy = session is not None and session in self._running()
        if copy:
            self._chat.noted(_COPY)
        self._ear = Ear(self._hear, self._clock)
        self._line = self._assistant.open(self._chat.folder, self._chat.mode, session, copy, self._ear)
        return self._line

    def _hear(self, ear: Ear, change: Callable[[Chat], None]) -> None:
        with self._changed:
            if ear is not self._ear:
                return
            change(self._chat)
            if ear.is_gone:
                self._line = self._ear = None
            self._changed.notify_all()
