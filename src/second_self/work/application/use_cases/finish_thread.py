from collections.abc import Callable
from dataclasses import replace

from second_self.work.application.picture_reader import PictureReader
from second_self.work.domain.ports.mark_repository import MarkRepository


class FinishThread:
    """This piece of work is done, so it can be let go."""

    def __init__(self, pictures: PictureReader, marks: MarkRepository, clock: Callable[[], float]) -> None:
        self._pictures = pictures
        self._marks = marks
        self._clock = clock

    def execute(self, thread: str) -> None:
        picture = self._pictures.read()
        found = picture.find_thread(thread)
        self._marks.save(found.id, replace(picture.mark_of(found), done_at=self._clock(), pinned=False))
