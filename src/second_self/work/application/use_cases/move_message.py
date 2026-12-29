from collections.abc import Callable

from second_self.work.application.picture_reader import PictureReader
from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.ports.correction_repository import CorrectionRepository


class MoveMessage:
    """One message belongs to another piece of work, or opens a new one."""

    def __init__(
        self, pictures: PictureReader, corrections: CorrectionRepository, clock: Callable[[], float]
    ) -> None:
        self._pictures = pictures
        self._corrections = corrections
        self._clock = clock

    def execute(self, message: str, thread: str | None) -> None:
        """`thread` is None when the message opens new work."""
        picture = self._pictures.read()
        found = picture.find_message(message)
        target = ThreadId(found.id) if thread is None else picture.find_thread(thread).id
        self._corrections.save([found.id], target, self._clock())
