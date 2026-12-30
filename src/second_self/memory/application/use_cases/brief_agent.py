from second_self.memory.application.dto.briefing import Briefing
from second_self.memory.application.dto.work_in_detail import WorkInDetail
from second_self.memory.application.telling import in_brief, latest
from second_self.work.application.use_cases.catch_up import CatchUp
from second_self.work.application.use_cases.list_threads import ListThreads
from second_self.work.application.use_cases.see_current_work import SeeCurrentWork
from second_self.work.application.use_cases.see_open_ends import SeeOpenEnds
from second_self.work.application.use_cases.see_own_commits import SeeOwnCommits
from second_self.work.application.use_cases.show_thread import ShowThread

_ACTIVE = 4  # besides the current one; more than that is not what anyone has in mind at once
_RECENT = 8
_HERE = 3
_OPEN = 6
_COMMITS = 5


class BriefAgent:
    """Tell an agent what the developer is working on: the closer to mind, the more detail."""

    def __init__(
        self,
        catch_up: CatchUp,
        current: SeeCurrentWork,
        threads: ListThreads,
        show: ShowThread,
        open_ends: SeeOpenEnds,
        own_commits: SeeOwnCommits,
    ) -> None:
        self._catch_up = catch_up
        self._current = current
        self._threads = threads
        self._show = show
        self._open_ends = open_ends
        self._own_commits = own_commits

    def execute(self, folder: str | None = None) -> Briefing:
        """`folder` is where the agent works. What was last done there is mentioned too."""
        self._catch_up.execute()
        work = self._current.execute()
        active = [thread.id for thread in work.active if thread.id != work.current.id]
        recent = [thread for thread in work.recent if thread.id != work.current.id]
        told = {work.current.id, *active[:_ACTIVE], *(thread.id for thread in recent[:_RECENT])}
        here = self._threads.execute(with_archive=True, folder=folder) if folder else []
        in_folder = here[0].project if here else None
        open_ends = sorted(self._open_ends.execute(), key=lambda end: end.project != in_folder)
        return Briefing(
            current=self._latest(work.current.id, count=3, asked=500, outcome=900),
            active=tuple(self._latest(thread, count=2, asked=300, outcome=400) for thread in active[:_ACTIVE]),
            recent=tuple(map(in_brief, recent[:_RECENT])),
            here=tuple(in_brief(thread) for thread in here if thread.id not in told)[:_HERE],
            detour_from=work.detour_from.name if work.detour_from else None,
            archived=work.archived,
            open=tuple(open_ends[:_OPEN]),
            own_commits=tuple(self._own_commits.execute()[:_COMMITS]),
        )

    def _latest(self, thread: str, count: int, asked: int, outcome: int) -> WorkInDetail:
        return latest(self._show.execute(thread), count, asked, outcome)
