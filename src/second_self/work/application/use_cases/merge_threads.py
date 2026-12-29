from collections.abc import Callable

from second_self.work.application.picture_reader import PictureReader
from second_self.work.domain.ports.correction_repository import CorrectionRepository


class MergeThreads:
    """Two threads are the same piece of work."""

    def __init__(
        self, pictures: PictureReader, corrections: CorrectionRepository, clock: Callable[[], float]
    ) -> None:
        self._pictures = pictures
        self._corrections = corrections
        self._clock = clock

    def execute(self, thread: str, into: str) -> None:
        picture = self._pictures.read()
        turns = [turn.id for turn in picture.find_thread(thread).turns]
        self._corrections.save(turns, picture.find_thread(into).id, self._clock())
