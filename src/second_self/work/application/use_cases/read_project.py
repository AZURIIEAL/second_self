from collections.abc import Collection
from dataclasses import replace

from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.errors import NothingRemembered
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.summaries import exchange_of, summarise_thread
from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.paths import is_within


class ReadProject:
    """What was said in exactly one project, for somebody who may know about that one only.

    The developer can put messages of two projects into one piece of work, and can change one project
    while being in another. Both would tell about a project that was not asked about.
    """

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self, project: str, without: Collection[str] = ()) -> list[ThreadDetail]:
        """The oldest first. What touched one of the folders in `without` is left out."""
        try:
            picture = self._pictures.read()
        except NothingRemembered:
            return []
        found = ((thread, _own(thread, project, without)) for thread in picture.threads)
        return [_detail(picture, thread, own, project) for thread, own in found if own]


def _own(thread: Thread, project: str, without: Collection[str]) -> list[Turn]:
    return [
        turn
        for turn in thread.turns
        if turn.project == project
        and not any(is_within(path, folder) for path in (*turn.files, *turn.changed) for folder in without)
    ]


def _detail(picture: WorkPicture, thread: Thread, own: list[Turn], project: str) -> ThreadDetail:
    summary = summarise_thread(picture, thread)
    if len(own) < len(thread.turns):  # its name, too, may come from what is left out
        name = " ".join(max((turn.text for turn in own[:3]), key=lambda text: min(len(text), 80)).split())
        summary = replace(summary, name=name, project=project, messages=len(own), last_at=own[-1].at)
    return ThreadDetail(summary, tuple(map(exchange_of, own)))
