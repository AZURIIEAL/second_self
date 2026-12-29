from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.summaries import summarise_message, summarise_thread


class ShowThread:
    """Everything said in one piece of work."""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self, thread: str) -> ThreadDetail:
        picture = self._pictures.read()
        found = picture.find_thread(thread)
        return ThreadDetail(summarise_thread(picture, found), tuple(map(summarise_message, found.turns)))
