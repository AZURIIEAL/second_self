"""Find the pieces of work that speak to a question."""

from collections.abc import Sequence
from typing import Final

from second_self.memory.application.dto.found_work import FoundWork
from second_self.memory.application.telling import excerpt, in_brief
from second_self.memory.domain.models.memory import Memory
from second_self.memory.domain.services.memory_search import COVERED, MemorySearch
from second_self.work.application.dto.thread_detail import ThreadDetail

_EXCERPTS: Final = 2  # for each piece of work


def find_work(
    question: str,
    details: Sequence[ThreadDetail],
    limit: int,
    asked: int,
    outcome: int,
    excerpts: int = _EXCERPTS,
    covering: float = COVERED,
) -> list[FoundWork]:
    """The best answer comes first. `asked` and `outcome` are the characters there is room for."""
    threads = {detail.thread.id: detail.thread for detail in details}
    exchanges = {exchange.id: exchange for detail in details for exchange in detail.exchanges}
    search = MemorySearch([memory for detail in details for memory in memories_of(detail)], covering)
    return [
        FoundWork(
            in_brief(threads[found.thread]),
            tuple(excerpt(exchanges[m.memory.id], asked, outcome) for m in found.matches[:excerpts]),
            max(match.covers for match in found.matches[:excerpts]),
        )
        for found in search.threads(question)[:limit]
    ]


def memories_of(detail: ThreadDetail) -> list[Memory]:
    """What there is to find in a piece of work. A question about past work is not an answer to one."""
    project = folder_name(detail.thread.project)
    return [
        Memory(
            id=exchange.id,
            thread=detail.thread.id,
            asked=exchange.asked,
            outcome=exchange.outcome,
            decided="\n".join(f"{decision.question} {decision.picked}" for decision in exchange.decisions),
            places=" ".join((project, *map(folder_name, exchange.changed))),
        )
        for exchange in detail.exchanges
        if exchange.is_work
    ]


def folder_name(path: str) -> str:
    return path.rsplit("/", 1)[-1]
