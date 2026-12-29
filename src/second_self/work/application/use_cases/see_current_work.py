from second_self.work.application.dto.current_work import CurrentWork
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.summaries import summarise_project, summarise_thread
from second_self.work.domain.models.layer import Layer
from second_self.work.domain.services.heat import UNLIKELY


class SeeCurrentWork:
    """What am I working on?"""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self) -> CurrentWork:
        picture = self._pictures.read()
        move = picture.movement
        work = [thread for thread in picture.threads if thread.is_work] or picture.threads
        warmest_first = sorted(work, key=picture.heat_of, reverse=True)
        threads = [summarise_thread(picture, thread) for thread in warmest_first]
        projects = [summarise_project(picture, project) for project in picture.projects]
        return CurrentWork(
            current=summarise_thread(picture, move.current),
            detour_from=summarise_thread(picture, move.detour_from) if move.detour_from else None,
            juggling=tuple(summarise_thread(picture, thread) for thread in move.juggling),
            drifting=tuple(summarise_thread(picture, thread) for thread in move.drifting),
            projects=tuple(sorted((p for p in projects if p.warmth >= UNLIKELY), key=lambda p: -p.warmth)),
            active=tuple(thread for thread in threads if thread.layer == Layer.ACTIVE),
            recent=tuple(thread for thread in threads if thread.layer == Layer.RECENT),
            archived=sum(thread.layer == Layer.ARCHIVE for thread in threads),
        )
