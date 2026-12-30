from collections.abc import Collection
from typing import Final

from second_self.memory.application.dto.project_memory import ProjectMemory
from second_self.memory.application.finding import find_work
from second_self.memory.application.telling import in_brief
from second_self.work.application.use_cases.read_project import ReadProject
from second_self.work.application.use_cases.sync_history import SyncHistory

_LATEST: Final = 6


class RememberProject:
    """What is remembered about exactly one project.

    It is told at more length than a search, because who gets it cannot ask further. Nothing is noted:
    a question of somebody else does not bring this work back to the developer's mind.
    """

    def __init__(self, sync: SyncHistory, read: ReadProject) -> None:
        self._sync = sync
        self._read = read

    def execute(self, question: str, project: str, without: Collection[str] = ()) -> ProjectMemory:
        """`project` is the whole path. Nothing that touched one of the folders in `without` is told."""
        self._sync.execute()
        details = self._read.execute(project, without)
        by_age = sorted((d for d in details if any(e.is_work for e in d.exchanges)), key=lambda d: -d.thread.last_at)
        return ProjectMemory(
            tuple(find_work(question, details, limit=5, asked=600, outcome=1800)),
            tuple(in_brief(detail.thread) for detail in by_age[:_LATEST]),
        )
