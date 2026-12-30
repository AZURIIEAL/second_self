from collections.abc import Callable

from second_self.team.application.errors import TeamError
from second_self.team.application.shared_projects import SharedProjects
from second_self.team.application.under_way import UnderWay
from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.ports.log import Log


class LockProject:
    """Nobody else may ask about this project. Or they may again."""

    def __init__(self, projects: SharedProjects, log: Log, under_way: UnderWay, clock: Callable[[], float]) -> None:
        self._projects = projects
        self._log = log
        self._under_way = under_way
        self._clock = clock

    def execute(self, project: str, locked: bool) -> None:
        if project not in self._projects.all():  # a lock on something else would only seem to lock
            raise TeamError("There is no such project here.")
        if locked is not self._projects.access().allows(project):
            return
        now = self._clock()
        if locked:
            self._projects.lock(project, now)
            self._under_way.stop_about(project)
        else:
            self._projects.unlock(project)
        self._log.note(Happening(now, HappeningKind.LOCKED if locked else HappeningKind.UNLOCKED, project=project))
