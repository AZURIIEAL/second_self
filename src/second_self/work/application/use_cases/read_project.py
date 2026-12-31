from collections.abc import Collection

from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.errors import NothingRemembered
from second_self.work.application.partly import detail_of_part, turns_within
from second_self.work.application.picture_reader import PictureReader


class ReadProject:
    """What was said in exactly one project, for somebody who may know about that one only."""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self, project: str, without: Collection[str] = ()) -> list[ThreadDetail]:
        """The oldest first. What touched one of the folders in `without` is left out."""
        try:
            picture = self._pictures.read()
        except NothingRemembered:
            return []
        found = ((thread, turns_within(thread, (project,), without)) for thread in picture.threads)
        return [detail_of_part(picture, thread, turns) for thread, turns in found if turns]
