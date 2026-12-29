"""Turn domain models into the plain values that leave the application."""

from second_self.work.application.dto.exchange import Exchange
from second_self.work.application.dto.project_summary import ProjectSummary
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.dto.thread_summary import ThreadSummary
from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.involvement import EDITED
from second_self.work.domain.models.project import Project
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.turn import Turn


def summarise_thread(picture: WorkPicture, thread: Thread) -> ThreadSummary:
    mark = picture.mark_of(thread)
    return ThreadSummary(
        id=thread.id,
        name=" ".join(mark.name.split()) if mark.name else thread.own_name,
        project=thread.project,
        layer=picture.layer_of(thread).value,
        warmth=1.0 if mark.pinned else picture.heat_of(thread),
        messages=len(thread.turns),
        last_at=thread.turns[-1].at,
        pinned=mark.pinned,
        unfinished=thread.has_loose_ends(),
    )


def summarise_project(picture: WorkPicture, project: Project) -> ProjectSummary:
    return ProjectSummary(project.path, picture.project_heat_of(project))


def detail_thread(picture: WorkPicture, thread: Thread) -> ThreadDetail:
    return ThreadDetail(summarise_thread(picture, thread), tuple(map(_exchange, thread.turns)))


def _exchange(turn: Turn) -> Exchange:
    return Exchange(
        id=turn.id,
        at=turn.at,
        asked=turn.text,
        outcome=turn.outcome or turn.reply,  # history from before outcomes were kept only has the reply
        edited=tuple(path for path, involvement in turn.files.items() if involvement >= EDITED),
        is_work=turn.is_work,
    )
