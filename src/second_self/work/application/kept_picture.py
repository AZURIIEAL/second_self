from typing import TypeAlias

from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.ids import ThreadId, TurnId
from second_self.work.domain.models.mark import Mark
from second_self.work.domain.models.revisit import Revisit
from second_self.work.domain.models.save_point import SavePoint
from second_self.work.domain.models.turn import Turn

Known: TypeAlias = tuple[list[Turn], dict[TurnId, ThreadId], dict[ThreadId, Mark], list[Revisit], list[SavePoint]]


class KeptPicture:
    """The picture that was worked out last.

    Working it out is slow, so it is kept until something it was made from changes. Whoever looks
    again and again, each time with a new connection to the database, can share one of these.
    """

    def __init__(self) -> None:
        self._last: tuple[Known, WorkPicture] | None = None

    def of(self, known: Known) -> WorkPicture:
        last = self._last
        if last is None or last[0] != known:
            last = (known, WorkPicture(*known))
            self._last = last
        return last[1]
