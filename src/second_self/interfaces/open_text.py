"""Say what was left open in one line each."""

from datetime import datetime
from pathlib import PurePosixPath
from typing import Final

from second_self.work.application.dto.open_end import OpenEnd
from second_self.work.application.dto.own_commit import OwnCommit

_ID: Final = 8  # characters that are enough to tell ids apart
_FILES: Final = 4  # named; the others are only counted


def open_line(end: OpenEnd, room: int = 400, with_project: bool = True) -> str:
    """`room` is how many letters a question may take."""
    where = f"{_project(end.project)}, " if with_project else ""
    to_read = f" [id {end.message[:_ID]}]" if end.message else ""
    return f"{where}{_day(end.at)}: {_what(end, room)}{to_read}"


def own_commit_line(commit: OwnCommit) -> str:
    return f"{_project(commit.project)}, {_day(commit.at)}: {' '.join(commit.subject.split())}"


def _what(end: OpenEnd, room: int) -> str:
    match end.kind:
        case "question":
            asked = " / ".join(end.questions)
            return f'an agent asked "{asked if len(asked) <= room else asked[: room - 1].rstrip() + "…"}" and got no answer'
        case "changes":
            alone = f"; changed while no agent was at work: {_named(end.by_hand)}" if end.by_hand else ""
            return f"{_counted(len(end.files), 'file')} changed and not committed ({_named(end.files)}){alone}"
        case "tests":
            return "the tests failed the last time they ran"


def _named(files: tuple[str, ...]) -> str:
    more = f" and {len(files) - _FILES} more" if len(files) > _FILES else ""
    return ", ".join(files[:_FILES]) + more


def _counted(count: int, what: str) -> str:
    return f"{count} {what}{'' if count == 1 else 's'}"


def _project(path: str) -> str:
    return PurePosixPath(path).name or path


def _day(at: float) -> str:
    return f"{datetime.fromtimestamp(at):%Y-%m-%d}"
