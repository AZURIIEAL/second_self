from second_self.work.domain.ports.project_move_repository import ProjectMoveRepository
from second_self.work.domain.services.paths import normalise_path


class RelocateProject:
    """A project folder was renamed or moved, and keeps its past."""

    def __init__(self, moves: ProjectMoveRepository) -> None:
        self._moves = moves

    def execute(self, old: str, new: str) -> None:
        self._moves.save(normalise_path(old), normalise_path(new))
