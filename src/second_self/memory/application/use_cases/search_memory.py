from second_self.memory.application.dto.found_work import FoundWork
from second_self.memory.application.finding import find_work, folder_name
from second_self.work.application.use_cases.read_threads import ReadThreads
from second_self.work.application.use_cases.sync_history import SyncHistory


class SearchMemory:
    """Find past work, however long ago it was."""

    def __init__(self, sync: SyncHistory, threads: ReadThreads) -> None:
        self._sync = sync
        self._threads = threads

    def execute(self, question: str, project: str | None = None, limit: int = 5) -> list[FoundWork]:
        """`project` is a project's name or part of it. The best answer comes first."""
        self._sync.execute()
        all_work = self._threads.execute()
        details = [d for d in all_work if not project or project.lower() in folder_name(d.thread.project)]
        return find_work(question, details, limit, asked=300, outcome=500)
