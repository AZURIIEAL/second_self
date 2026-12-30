from second_self.work.domain.ports.project_move_repository import ProjectMoveRepository
from second_self.work.domain.ports.turn_repository import TurnRepository
from second_self.work.domain.services.relocation import path_today


class ListProjects:
    """Every project something was said in, the latest first."""

    def __init__(self, turns: TurnRepository, moves: ProjectMoveRepository) -> None:
        self._turns = turns
        self._moves = moves

    def execute(self) -> list[str]:
        moves = self._moves.all()
        return list(dict.fromkeys(path_today(turn.project, moves) for turn in reversed(self._turns.all())))
