from second_self.work.application.dto.thread_summary import ThreadSummary
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.summaries import summarise_thread
from second_self.work.domain.models.layer import Layer


class ListThreads:
    """Every piece of work, the latest first."""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self, with_archive: bool = False, folder: str | None = None) -> list[ThreadSummary]:
        """With a folder, only the work of the project that folder is in."""
        picture = self._pictures.read()
        latest_first = sorted(picture.threads, key=lambda thread: -thread.last_tick)
        if folder is not None:
            project = picture.project_at(folder)
            latest_first = [thread for thread in latest_first if thread.is_work and thread.project == project]
        threads = [summarise_thread(picture, thread) for thread in latest_first]
        return [thread for thread in threads if with_archive or thread.layer != Layer.ARCHIVE]
