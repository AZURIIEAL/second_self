from typing import TypeAlias

from second_self.work.application.errors import NothingRemembered
from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.ids import ThreadId, TurnId
from second_self.work.domain.models.mark import Mark
from second_self.work.domain.models.revisit import Revisit
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.ports.correction_repository import CorrectionRepository
from second_self.work.domain.ports.mark_repository import MarkRepository
from second_self.work.domain.ports.project_move_repository import ProjectMoveRepository
from second_self.work.domain.ports.revisit_repository import RevisitRepository
from second_self.work.domain.ports.turn_repository import TurnRepository
from second_self.work.domain.services.relocation import relocate

_Known: TypeAlias = tuple[list[Turn], dict[TurnId, ThreadId], dict[ThreadId, Mark], list[Revisit]]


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
        self._last: tuple[_Known, WorkPicture] | None = None

    def read(self) -> WorkPicture:
        turns = relocate(self._turns.all(), self._moves.all())
        if not turns:
            raise NothingRemembered("Nothing here yet.")
        known = (turns, self._corrections.all(), self._marks.all(), self._revisits.all())
        # Working out the picture is slow, so it is kept until something it was made from changes.
        if self._last is None or self._last[0] != known:
            self._last = (known, WorkPicture(*known))
        return self._last[1]
