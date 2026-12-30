"""Write down what is remembered, for the agent that answers."""

from datetime import datetime

from second_self.memory.application.dto.excerpt import Excerpt
from second_self.memory.application.dto.found_work import FoundWork
from second_self.memory.application.dto.project_memory import ProjectMemory
from second_self.memory.application.dto.work_in_brief import WorkInBrief
from second_self.memory.application.dto.work_in_detail import WorkInDetail


def memory_text(memory: ProjectMemory) -> str:
    parts = [_found(work) for work in memory.found]
    if memory.latest:
        parts.append("## Worked on last, whether it has to do with the question or not\n" + "\n".join(map(_latest, memory.latest)))
    return "\n\n".join(parts)


def _found(found: FoundWork) -> str:
    return f"## {_name(found.work)}\n" + "\n".join(map(_excerpt, found.excerpts))


def _latest(work: WorkInDetail) -> str:
    return "\n".join((f"### {_name(work.work)}", *map(_excerpt, work.excerpts)))


def _name(work: WorkInBrief) -> str:
    unfinished = ", not finished: some of it may not be in the code yet" if work.unfinished else ""
    return f"{work.name[:120]} [note {work.id}] (last on {_day(work.last_at)}{unfinished})"


def _excerpt(excerpt: Excerpt) -> str:
    lines = [f"- {_day(excerpt.at)}, the developer said: {_inline(excerpt.asked)}"]
    lines += [f"  They decided: {_inline(decision)}" for decision in excerpt.decided]
    if excerpt.outcome:
        lines.append(f"  What came of it: {_inline(excerpt.outcome)}")
    return "\n".join(lines)


def _inline(text: str) -> str:
    return "\n  ".join(line.strip() for line in text.splitlines() if line.strip())


def _day(at: float) -> str:
    return f"{datetime.fromtimestamp(at):%Y-%m-%d}"
