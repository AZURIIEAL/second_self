from second_self.work.application.dto.shared_file import SharedFile
from second_self.work.application.dto.tied_work import TiedWork
from second_self.work.application.dto.work_tie import WorkTie
from second_self.work.application.errors import NothingRemembered
from second_self.work.application.picture_reader import PictureReader


class SeeTies:
    """Which pieces of work used the same files."""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self) -> TiedWork:
        try:
            picture = self._pictures.read()
        except NothingRemembered:
            return TiedWork()
        named = {path for tie in picture.ties for path in tie.files}
        return TiedWork(
            ties=tuple(WorkTie(tie.one, tie.other, tie.strength, tie.files) for tie in picture.ties),
            files=tuple(SharedFile(path, tuple(picture.users_of_files[path])) for path in sorted(named)),
        )
