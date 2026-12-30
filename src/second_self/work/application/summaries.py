"""Turn domain models into the plain values that leave the application."""

from second_self.work.application.dto.decision import Decision
from second_self.work.application.dto.exchange import Exchange
from second_self.work.application.dto.project_summary import ProjectSummary
from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.dto.thread_summary import ThreadSummary
from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.choice import Choice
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
        quiet_for=picture.quiet_for(thread),
        pinned=mark.pinned,
        unfinished=picture.is_unfinished(thread),
    )


def summarise_project(picture: WorkPicture, project: Project) -> ProjectSummary:
    return ProjectSummary(project.path, picture.project_heat_of(project))


def detail_thread(picture: WorkPicture, thread: Thread) -> ThreadDetail:
    return ThreadDetail(summarise_thread(picture, thread), tuple(map(exchange_of, thread.turns)))


def exchange_of(turn: Turn) -> Exchange:
    return Exchange(
        id=turn.id,
        session=turn.session,
        at=turn.at,
        asked=turn.text,
        outcome=turn.outcome or turn.reply,  # history from before outcomes were kept only has the reply
        changed=turn.changed,
        decisions=tuple(map(_decision, turn.choices)),
        is_work=turn.is_work,
    )


def _decision(choice: Choice) -> Decision:
    turned_down = tuple(option for option in choice.options if option not in choice.picked)
    return Decision(choice.question, choice.picked, turned_down)
