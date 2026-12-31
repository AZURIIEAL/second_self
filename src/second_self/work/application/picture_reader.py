from second_self.work.application.errors import NothingRemembered
from second_self.work.application.kept_picture import KeptPicture
from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.save_point import SavePoint
from second_self.work.domain.ports.correction_repository import CorrectionRepository
from second_self.work.domain.ports.mark_repository import MarkRepository
from second_self.work.domain.ports.project_move_repository import ProjectMoveRepository
from second_self.work.domain.ports.revisit_repository import RevisitRepository
from second_self.work.domain.ports.save_point_repository import SavePointRepository
from second_self.work.domain.ports.turn_repository import TurnRepository
from second_self.work.domain.services.relocation import path_today, relocate


class PictureReader:
    """Works out the current picture from everything that is remembered."""

    def __init__(
        self,
        turns: TurnRepository,
        corrections: CorrectionRepository,
        marks: MarkRepository,
        moves: ProjectMoveRepository,
        revisits: RevisitRepository,
        saves: SavePointRepository,
        kept: KeptPicture | None = None,
    ) -> None:
        """`kept` can be shared with other readers of the same memory."""
        self._turns = turns
        self._corrections = corrections
        self._marks = marks
        self._moves = moves
        self._revisits = revisits
        self._saves = saves
        self._kept = kept or KeptPicture()

    def read(self) -> WorkPicture:
        moves = self._moves.all()
        turns = relocate(self._turns.all(), moves)
        if not turns:
            raise NothingRemembered("Nothing here yet.")
        saves = [SavePoint(path_today(point.project, moves), point.at) for point in self._saves.all()]
        return self._kept.of((turns, self._corrections.all(), self._marks.all(), self._revisits.all(), saves))
