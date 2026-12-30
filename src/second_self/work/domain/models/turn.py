import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Final

from second_self.work.domain.models.choice import Choice
from second_self.work.domain.models.ids import SessionId, TurnId

_ITEM: Final = re.compile(r"^\s*(?:\d+[.)]|[-*])\s+")
_SENTENCE: Final = re.compile(r"(?<=[.!?:])\s+")


@dataclass(frozen=True, slots=True)
class Turn:
    """One thing the developer asked for, together with what happened because of it."""

    id: TurnId
    session: SessionId
    at: float
    project: str
    branch: str
    text: str
    files: Mapping[str, float] = field(default_factory=dict)  # path -> involvement, a clue to the topic
    commits: int = 0
    merged: bool = False
    tests_failing: bool | None = None  # None: no tests were run
    reply: str = ""  # how the agent described the work; used to tell topics apart, never to learn about you
    title: str = ""  # the session's title, on its first turn only
    outcome: str = ""  # what the agent reported at the end, which is what there is to remember
    changed: tuple[str, ...] = ()  # files that got new contents, by an editor or by a command
    choices: tuple[Choice, ...] = ()  # what the developer decided when the agent asked
    only_memory: bool = False  # the agent did nothing but ask this memory
    until: float | None = None  # when the agent last did something for it, if that is known

    @property
    def ended(self) -> float:
        return self.at if self.until is None else self.until

    @property
    def questions(self) -> tuple[str, ...]:
        """What the agent asked at the very end, which is where it waits for an answer."""
        lines = [line for line in self.outcome.splitlines() if line.strip()]
        if not lines or not _plain(lines[-1]).endswith("?"):
            return ()
        if not _ITEM.match(lines[-1]):
            return tuple(part for part in _SENTENCE.split(_plain(lines[-1])) if part.endswith("?"))
        asked: list[str] = []
        for line in reversed(lines):  # a list of questions, some with an explanation after them
            if not _ITEM.match(line):
                break
            if "?" in line:
                asked.insert(0, _plain(line))
        return tuple(asked)

    @property
    def saved(self) -> bool:
        return self.commits > 0 or self.merged

    @property
    def is_work(self) -> bool:
        """Asking what you were working on is not work, and neither is a message nobody answered yet."""
        return (bool(self.reply) or bool(self.changed) or bool(self.choices)) and not self.only_memory


def _plain(line: str) -> str:
    """Without the marks of a list or of bold text."""
    return _ITEM.sub("", line).replace("**", "").strip().rstrip("*_ ")
