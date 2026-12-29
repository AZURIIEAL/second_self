from second_self.memory.application.dto.found_work import FoundWork
from second_self.memory.application.telling import excerpt, in_brief
from second_self.memory.domain.models.memory import Memory
from second_self.memory.domain.services.memory_search import MemorySearch
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.use_cases.read_threads import ReadThreads
from second_self.work.application.use_cases.sync_history import SyncHistory

_EXCERPTS = 2  # for each piece of work


class SearchMemory:
    """Find past work, however long ago it was."""

    def __init__(self, sync: SyncHistory, threads: ReadThreads) -> None:
        self._sync = sync
        self._threads = threads

    def execute(self, question: str, project: str | None = None, limit: int = 5) -> list[FoundWork]:
        """`project` is a project's name or part of it. The best answer comes first."""
        self._sync.execute()
        details = [d for d in self._threads.execute() if not project or project.lower() in _folder(d.thread.project)]
        threads = {detail.thread.id: detail.thread for detail in details}
        exchanges = {exchange.id: exchange for detail in details for exchange in detail.exchanges}
        search = MemorySearch([memory for detail in details for memory in memories_of(detail)])
        return [
            FoundWork(
                in_brief(threads[found.thread]),
                tuple(excerpt(exchanges[m.memory.id], asked=300, outcome=500) for m in found.matches[:_EXCERPTS]),
                max(match.covers for match in found.matches[:_EXCERPTS]),
            )
            for found in search.threads(question)[:limit]
        ]


def memories_of(detail: ThreadDetail) -> list[Memory]:
    """What there is to find in a piece of work. A question about past work is not an answer to one."""
    project = _folder(detail.thread.project)
    return [
        Memory(
            id=exchange.id,
            thread=detail.thread.id,
            asked=exchange.asked,
            outcome=exchange.outcome,
            decided="\n".join(f"{decision.question} {decision.picked}" for decision in exchange.decisions),
            places=" ".join((project, *map(_folder, exchange.changed))),
        )
        for exchange in detail.exchanges
        if exchange.is_work
    ]


def _folder(path: str) -> str:
    return path.rsplit("/", 1)[-1]
