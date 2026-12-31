from bisect import bisect_right
from collections.abc import Collection, Mapping
from dataclasses import replace

from second_self.work.application.dto.part_of_work import PartOfWork
from second_self.work.application.dto.shared_file import SharedFile
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.dto.tied_work import TiedWork
from second_self.work.application.dto.work_tie import WorkTie
from second_self.work.application.errors import NothingRemembered
from second_self.work.application.partly import detail_of_part, turns_within
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.turn import Turn


class ReadPart:
    """All work in some of the projects, for somebody who may not even know that there are others."""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self, projects: Collection[str], without: Collection[str] = ()) -> PartOfWork:
        """What touched one of the folders in `without` is left out, wherever it was done."""
        try:
            picture = self._pictures.read()
        except NothingRemembered:
            return PartOfWork()
        own = {thread.id: turns for thread in picture.threads if (turns := turns_within(thread, projects, without))}
        told = sorted(turn.at for turns in own.values() for turn in turns)
        details = [
            _counted_again(detail_of_part(picture, thread, own[thread.id]), told)
            for thread in picture.threads
            if thread.id in own
        ]
        details.sort(key=lambda detail: -detail.thread.last_at)
        return PartOfWork(tuple(details), _ties(picture, own))


def _counted_again(detail: ThreadDetail, told: list[float]) -> ThreadDetail:
    """How much was said since counts only what is told, or it would tell how much there is besides."""
    return replace(detail, thread=replace(detail.thread, quiet_for=len(told) - bisect_right(told, detail.thread.last_at)))


def _ties(picture: WorkPicture, own: Mapping[ThreadId, list[Turn]]) -> TiedWork:
    """Only what is told ties work together: two pieces can share a file in a part that is left out."""
    used = {id: {path for turn in turns for path in (*turn.files, *turn.changed)} for id, turns in own.items()}
    ties = []
    for tie in picture.ties:
        files = tuple(path for path in tie.files if path in used.get(tie.one, ()) and path in used.get(tie.other, ()))
        if files:
            ties.append(WorkTie(tie.one, tie.other, tie.strength, files))
    named = sorted({path for tie in ties for path in tie.files})
    users = {path: tuple(id for id in picture.users_of_files[path] if path in used.get(id, ())) for path in named}
    return TiedWork(tuple(ties), tuple(SharedFile(path, users[path]) for path in named))
