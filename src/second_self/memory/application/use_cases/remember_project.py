from collections.abc import Collection
from dataclasses import replace
from typing import Final

from second_self.memory.application.dto.project_memory import ProjectMemory
from second_self.memory.application.dto.work_in_detail import WorkInDetail
from second_self.memory.application.finding import find_work
from second_self.memory.application.telling import latest
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.use_cases.read_project import ReadProject
from second_self.work.application.use_cases.sync_history import SyncHistory

_LATEST: Final = 4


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
        # Whatever has a word in common is told: who reads it can see for themselves what matters.
        found = find_work(question, details, limit=5, asked=500, outcome=1400, excerpts=3, covering=0.0)
        told = {excerpt.id for work in found for excerpt in work.excerpts}
        return ProjectMemory(tuple(found), tuple(_rest(detail, told) for detail in by_age[:_LATEST]))


def _rest(detail: ThreadDetail, told: Collection[str]) -> WorkInDetail:
    work = latest(detail, count=2, asked=200, outcome=600)
    return replace(work, excerpts=tuple(excerpt for excerpt in work.excerpts if excerpt.id not in told))
