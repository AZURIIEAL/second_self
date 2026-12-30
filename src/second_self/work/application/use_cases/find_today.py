from collections.abc import Iterable

from second_self.work.domain.ports.project_move_repository import ProjectMoveRepository
from second_self.work.domain.services.relocation import path_today


class FindToday:
    """Where these projects are today. A folder may have been renamed since."""

    def __init__(self, moves: ProjectMoveRepository) -> None:
        self._moves = moves

    def execute(self, projects: Iterable[str]) -> frozenset[str]:
        moves = self._moves.all()
        return frozenset(path_today(project, moves) for project in projects)
