from second_self.work.application.dto.thread_summary import ThreadSummary
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.summaries import summarise_thread
from second_self.work.domain.models.layer import Layer
from second_self.work.domain.services.paths import is_within, normalise_path


class ListThreads:
    """Every piece of work, the latest first."""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self, with_archive: bool = False, folder: str | None = None) -> list[ThreadSummary]:
        """With a folder, only the work of the project that folder is in."""
        picture = self._pictures.read()
        latest_first = sorted(picture.threads, key=lambda thread: -thread.last_tick)
        if folder is not None:
            around = {t.project for t in latest_first if is_within(normalise_path(folder), t.project)}
            project = max(around, key=len, default=None)  # a folder of projects is not the project itself
            latest_first = [thread for thread in latest_first if thread.is_work and thread.project == project]
        threads = [summarise_thread(picture, thread) for thread in latest_first]
        return [thread for thread in threads if with_archive or thread.layer != Layer.ARCHIVE]
