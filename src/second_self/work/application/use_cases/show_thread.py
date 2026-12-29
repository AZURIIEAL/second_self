from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.summaries import detail_thread


class ShowThread:
    """Everything said in one piece of work."""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self, thread: str) -> ThreadDetail:
        picture = self._pictures.read()
        return detail_thread(picture, picture.find_thread(thread))
