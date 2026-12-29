"""Write answers as text for a terminal."""

from collections.abc import Iterable
from datetime import datetime
from typing import Final

from second_self.work.application.dto.current_work import CurrentWork
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.dto.thread_summary import ThreadSummary

_ID: Final = 6  # characters that are enough to tell ids apart


def current_work_text(work: CurrentWork) -> str:
    lines = [f"You are on: {_short(work.current.name)}  [{_folder(work.current.project)}]"]
    if work.detour_from:
        lines.append(f"Looks like a detour from: {_short(work.detour_from.name)}")
    if work.juggling:
        lines.append(f"Juggling: {_names(work.juggling)}")
    if work.drifting:
        lines.append(f"Drifting away from: {_names(work.drifting)}")
    lines += ["", "Projects", *(f"  {project.warmth:4.0%}  {_folder(project.path)}" for project in work.projects)]
    for title, threads in (("Active", work.active), ("Recent", work.recent)):
        lines += ["", title, *(map(thread_line, threads) if threads else ["  nothing"])]
    lines += ["", f"Archive: {work.archived} threads (second-self threads --all)"]
    return "\n".join(lines)


def thread_line(thread: ThreadSummary) -> str:
    notes = [f"{thread.messages} msg"]
    if thread.pinned:
        notes.append("pinned")
    if thread.unfinished:
        notes.append("uncommitted or failing")
    about = f"{_folder(thread.project)}: {_short(thread.name)}"
    return f"  {thread.id[:_ID]}  {thread.warmth:4.0%}  {about}  ({', '.join(notes)})"


def thread_text(detail: ThreadDetail) -> str:
    thread = detail.thread
    lines = [_short(thread.name, 200), f"{thread.project}  layer: {thread.layer}", ""]
    for exchange in detail.exchanges:
        said = " ".join(exchange.asked.split())[:110]
        lines.append(f"  {exchange.id[:_ID]}  {datetime.fromtimestamp(exchange.at):%d %b %H:%M}  {said}")
    return "\n".join(lines)


def _names(threads: Iterable[ThreadSummary]) -> str:
    return " | ".join(_short(thread.name, 40) for thread in threads)


def _short(text: str, width: int = 68) -> str:
    return text if len(text) <= width else text[: width - 1] + "…"


def _folder(path: str) -> str:
    return path.rsplit("/", 1)[-1]
