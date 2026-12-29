from collections.abc import Callable

from second_self.work.application.picture_reader import PictureReader
from second_self.work.domain.models.revisit import Revisit
from second_self.work.domain.ports.revisit_repository import RevisitRepository


class RevisitThread:
    """Past work was brought back to mind, so it is fresh again."""

    def __init__(self, pictures: PictureReader, revisits: RevisitRepository, clock: Callable[[], float]) -> None:
        self._pictures = pictures
        self._revisits = revisits
        self._clock = clock

    def execute(self, thread: str) -> None:
        found = self._pictures.read().find_thread(thread)
        self._revisits.save(Revisit(found.id, self._clock()))
