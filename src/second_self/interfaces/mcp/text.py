"""Write answers for an agent to read: plain, short, and with ids to ask further."""

from collections.abc import Iterable, Sequence
from datetime import datetime
from typing import Final

from second_self.interfaces.open_text import open_line, own_commit_line
from second_self.memory.application.dto.briefing import Briefing
from second_self.memory.application.dto.excerpt import Excerpt
from second_self.memory.application.dto.found_work import FoundWork
from second_self.memory.application.dto.work_in_brief import WorkInBrief
from second_self.memory.application.dto.work_in_detail import WorkInDetail

_ID: Final = 8  # characters that are enough to tell ids apart


def briefing_text(briefing: Briefing) -> str:
    parts = [f"# Working on now\n\n{_detail(briefing.current)}"]
    if briefing.detour_from:
        parts.append(f"This looks like a short side trip from: {_name(briefing.detour_from)}")
    if briefing.active:
        parts.append("# Also active\n\n" + "\n\n".join(map(_detail, briefing.active)))
    if briefing.open:
        parts.append("# Left open\n\n" + "\n".join(f"- {open_line(end)}" for end in briefing.open))
    if briefing.own_commits:
        own = "\n".join(f"- {own_commit_line(commit)}" for commit in briefing.own_commits)
        parts.append(f"# Committed by the developer without an agent\n\n{own}")
    if briefing.recent:
        parts.append("# Recently stepped away from\n\n" + _list(briefing.recent))
    if briefing.here:
        parts.append("# Done earlier in this folder\n\n" + _list(briefing.here))
    parts.append(f"{briefing.archived} older pieces of work are in the archive. search_memory finds them.")
    return "\n\n".join(parts)


def found_text(question: str, found: Sequence[FoundWork]) -> str:
    if not found:
        return f"Nothing in past work speaks to: {question}"
    parts = [f"Past work that speaks to: {question}\nThe best answer comes first. recall_work(id) tells one in full."]
    for work in found:
        excerpts = "\n".join(map(_excerpt, work.excerpts))
        parts.append(f"## {_line(work.work)}\nSpeaks to {work.covers:.0%} of the question.\n{excerpts}")
    return "\n\n".join(parts)


def recalled_text(told: WorkInDetail) -> str:
    return f"# {_detail(told)}"


def _detail(told: WorkInDetail) -> str:
    lines = [_line(told.work)]
    if told.edited:
        lines.append("Files changed last: " + ", ".join(told.edited))
    for number, excerpt in enumerate(told.excerpts):
        lines.append(_excerpt(excerpt))
        if number == 0 and told.left_out:
            lines.append(f"- ({told.left_out} messages left out here)")
    return "\n".join(lines)


def _list(works: Iterable[WorkInBrief]) -> str:
    return "\n".join(f"- {_line(work)}" for work in works)


def _line(work: WorkInBrief) -> str:
    count = "1 message" if work.messages == 1 else f"{work.messages} messages, the last"
    notes = [work.project, work.layer, f"{count} on {_day(work.last_at)}"]
    if work.unfinished:
        notes.append("has changes that were not committed, or failing tests")
    return f"{_name(work.name)} [id {work.id[:_ID]}] ({'; '.join(notes)})"


def _excerpt(excerpt: Excerpt) -> str:
    lines = [f"- {_day(excerpt.at)} [id {excerpt.id[:_ID]}] Developer: {_inline(excerpt.asked)}"]
    lines += [f"  Decided: {_inline(decision)}" for decision in excerpt.decided]
    if excerpt.outcome:
        lines.append(f"  Result: {_inline(excerpt.outcome)}")
    return "\n".join(lines)


def _name(name: str) -> str:
    return name if len(name) <= 90 else name[:89] + "…"


def _inline(text: str) -> str:
    """Keep lines apart without letting them look like the headings of this answer."""
    return "\n  ".join(line.strip() for line in text.splitlines() if line.strip())


def _day(at: float) -> str:
    return f"{datetime.fromtimestamp(at):%Y-%m-%d %H:%M}"
