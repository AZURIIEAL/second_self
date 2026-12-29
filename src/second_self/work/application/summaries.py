"""Turn domain models into the plain values that leave the application."""

from second_self.work.application.dto.message_summary import MessageSummary
from second_self.work.application.dto.project_summary import ProjectSummary
from second_self.work.application.dto.thread_summary import ThreadSummary
from second_self.work.application.work_picture import WorkPicture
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
        pinned=mark.pinned,
        unfinished=thread.has_loose_ends(),
    )


def summarise_project(picture: WorkPicture, project: Project) -> ProjectSummary:
    return ProjectSummary(project.path, picture.project_heat_of(project))


def summarise_message(turn: Turn) -> MessageSummary:
    return MessageSummary(turn.id, turn.at, turn.text)
