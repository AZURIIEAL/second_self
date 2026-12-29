from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.summaries import detail_thread


class ReadThreads:
    """Every piece of work with everything said in it, the oldest first."""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self) -> list[ThreadDetail]:
        picture = self._pictures.read()
        return [detail_thread(picture, thread) for thread in picture.threads]
