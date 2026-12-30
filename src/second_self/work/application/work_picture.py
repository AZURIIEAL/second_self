from bisect import bisect_right
from collections.abc import Iterable, Mapping, Sequence
from functools import cached_property
from typing import TypeVar

from second_self.work.application.errors import WorkError
from second_self.work.domain.models.ids import ThreadId, TurnId
from second_self.work.domain.models.layer import Layer
from second_self.work.domain.models.mark import Mark
from second_self.work.domain.models.movement import Movement
from second_self.work.domain.models.project import Project
from second_self.work.domain.models.revisit import Revisit
from second_self.work.domain.models.rhythm import Rhythm
from second_self.work.domain.models.save_point import SavePoint
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.tie import Tie
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.heat import heat, layer_of
from second_self.work.domain.services.movement_detector import detect_movement
from second_self.work.domain.services.paths import is_within, normalise_path
from second_self.work.domain.services.project_grouping import group_by_project
from second_self.work.domain.services.rhythm_learner import learn_rhythm
from second_self.work.domain.services.ties import tie_together, users_of_files
from second_self.work.domain.services.tracker import track

Found = TypeVar("Found")


class WorkPicture:
    """How the developer's work looks right now: threads, their heat, and the marks on them."""

    def __init__(
        self,
        turns: Sequence[Turn],
        corrections: Mapping[TurnId, ThreadId],
        marks: Mapping[ThreadId, Mark],
        revisits: Iterable[Revisit] = (),
        saves: Iterable[SavePoint] = (),
    ) -> None:
        self.turns = turns
        tracker = track(turns, corrections=corrections)
        self.threads = list(tracker.threads.values())
        self._now = tracker.tick
        self._times = [turn.at for turn in turns]
        self._placed = tracker.placed
        # A correction can fold one thread into another. Names, pins and old ids then
        # follow the work to the thread it is in now, whose own mark comes last and wins.
        self._marks: dict[ThreadId, Mark] = {}
        for thread, mark in sorted(marks.items(), key=lambda item: item[0] in tracker.threads):
            self._marks[tracker.placed.get(TurnId(thread), thread)] = mark
        for revisit in revisits:
            looked_at = tracker.threads.get(tracker.placed.get(TurnId(revisit.thread), revisit.thread))
            tick = bisect_right(self._times, revisit.at)
            if looked_at and tick >= looked_at.ticks[0]:
                looked_at.revisits.append(tick)
        for point in saves:
            tick = bisect_right(self._times, point.at)
            for saved in self.threads:
                if saved.project == point.project:
                    saved.saves[tick] = max(point.at, saved.saves.get(tick, 0.0))

    @cached_property
    def projects(self) -> list[Project]:
        return group_by_project(self.threads)

    @cached_property
    def movement(self) -> Movement:
        work = [thread for thread in self.threads if thread.is_work]
        return detect_movement(work or self.threads, self._now, self._rhythm)

    @cached_property
    def users_of_files(self) -> dict[str, dict[ThreadId, float]]:
        return users_of_files(self.threads)

    @cached_property
    def ties(self) -> list[Tie]:
        return tie_together(self.users_of_files)

    def mark_of(self, thread: Thread) -> Mark:
        return self._marks.get(thread.id, Mark())

    def layer_of(self, thread: Thread) -> Layer:
        return layer_of(thread, self._now, self._rhythm, self.mark_of(thread))

    def heat_of(self, thread: Thread) -> float:
        return heat(thread, self._now, self._rhythm)

    def quiet_for(self, thread: Thread) -> int:
        """How many messages were about something else since this was last touched."""
        return self._now - thread.last_tick

    def is_unfinished(self, thread: Thread) -> bool:
        """Tests that failed here and passed later in the same project are nobody's worry any more."""
        failing = thread.is_failing() and any(p.path == thread.project and p.is_failing() for p in self.projects)
        return thread.is_uncommitted() or failing

    def project_heat_of(self, project: Project) -> float:
        return heat(project, self._now, self._project_rhythm)

    def project_at(self, folder: str) -> str | None:
        """The project this folder is in. A folder of projects is not the project itself."""
        folder = normalise_path(folder)
        return max((t.project for t in self.threads if is_within(folder, t.project)), key=len, default=None)

    def find_thread(self, start: str) -> Thread:
        """The one thread whose id starts like this, or that a message starting like this is in."""
        start = start.lower()
        ids = {thread.id for thread in self.threads if thread.id.startswith(start)}
        ids = ids or {thread for turn, thread in self._placed.items() if turn.startswith(start)}
        return _only([thread for thread in self.threads if thread.id in ids], "thread", start)

    def find_message(self, start: str) -> Turn:
        start = start.lower()
        return _only([t for thread in self.threads for t in thread.turns if t.id.startswith(start)], "message", start)

    @cached_property
    def _rhythm(self) -> Rhythm:
        return learn_rhythm(self.threads, self._now, self._times)

    @cached_property
    def _project_rhythm(self) -> Rhythm:
        return learn_rhythm(self.projects, self._now, self._times)


def _only(found: Sequence[Found], what: str, start: str) -> Found:
    if len(found) != 1:
        raise WorkError(f"{f'More than one {what}' if found else f'No {what}'} starts with '{start}'.")
    return found[0]
