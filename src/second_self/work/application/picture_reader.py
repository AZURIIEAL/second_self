from second_self.work.application.errors import NothingRemembered
from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.ports.correction_repository import CorrectionRepository
from second_self.work.domain.ports.mark_repository import MarkRepository
from second_self.work.domain.ports.project_move_repository import ProjectMoveRepository
from second_self.work.domain.ports.revisit_repository import RevisitRepository
from second_self.work.domain.ports.turn_repository import TurnRepository
from second_self.work.domain.services.relocation import relocate


class PictureReader:
    """Works out the current picture from everything that is remembered."""

    def __init__(
        self,
        turns: TurnRepository,
        corrections: CorrectionRepository,
        marks: MarkRepository,
        moves: ProjectMoveRepository,
        revisits: RevisitRepository,
    ) -> None:
        self._turns = turns
        self._corrections = corrections
        self._marks = marks
        self._moves = moves
        self._revisits = revisits

    def read(self) -> WorkPicture:
        turns = relocate(self._turns.all(), self._moves.all())
        if not turns:
            raise NothingRemembered("Nothing here yet.")
        return WorkPicture(turns, self._corrections.all(), self._marks.all(), self._revisits.all())
