"""Tell about some projects only, for somebody who may not know about the others.

The developer can put messages of two projects into one piece of work, and can change one project
while being in another. Both would tell about a project that is not theirs to know.
"""

from collections.abc import Collection
from dataclasses import replace

from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.summaries import exchange_of, summarise_thread
from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.paths import is_within


def turns_within(thread: Thread, projects: Collection[str], without: Collection[str]) -> list[Turn]:
    """What was said in these projects. What touched one of the folders in `without` is left out."""
    return [turn for turn in thread.turns if turn.project in projects and not _touches(turn, without)]


def detail_of_part(picture: WorkPicture, thread: Thread, turns: list[Turn]) -> ThreadDetail:
    summary = summarise_thread(picture, thread)
    if len(turns) < len(thread.turns):  # its name and its project, too, may come from what is left out
        name = " ".join(max((turn.text for turn in turns[:3]), key=lambda text: min(len(text), 80)).split())
        summary = replace(summary, name=name, project=turns[-1].project, messages=len(turns), last_at=turns[-1].at)
    return ThreadDetail(summary, tuple(map(exchange_of, turns)))


def _touches(turn: Turn, folders: Collection[str]) -> bool:
    return any(is_within(path, folder) for path in (*turn.files, *turn.changed) for folder in folders)
