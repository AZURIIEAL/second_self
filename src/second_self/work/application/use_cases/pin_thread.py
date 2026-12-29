from dataclasses import replace

from second_self.work.application.picture_reader import PictureReader
from second_self.work.domain.ports.mark_repository import MarkRepository


class PinThread:
    """Keep a piece of work active, or let it fade again."""

    def __init__(self, pictures: PictureReader, marks: MarkRepository) -> None:
        self._pictures = pictures
        self._marks = marks

    def execute(self, thread: str, pinned: bool) -> None:
        picture = self._pictures.read()
        found = picture.find_thread(thread)
        self._marks.save(found.id, replace(picture.mark_of(found), pinned=pinned))
