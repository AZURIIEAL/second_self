from second_self.work.application.picture_reader import PictureReader
from second_self.work.domain.ports.settled_repository import SettledRepository


class SettleQuestion:
    """This question needs no answer any more. Or it does after all."""

    def __init__(self, pictures: PictureReader, settled: SettledRepository) -> None:
        self._pictures = pictures
        self._settled = settled

    def execute(self, message: str, settled: bool) -> None:
        self._settled.save(self._pictures.read().find_message(message).id, settled)
