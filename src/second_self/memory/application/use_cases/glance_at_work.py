from second_self.memory.application.dto.glance import Glance
from second_self.memory.application.telling import in_brief, latest
from second_self.work.application.use_cases.catch_up import CatchUp
from second_self.work.application.use_cases.list_threads import ListThreads
from second_self.work.application.use_cases.see_current_work import SeeCurrentWork
from second_self.work.application.use_cases.see_open_ends import SeeOpenEnds
from second_self.work.application.use_cases.see_own_commits import SeeOwnCommits
from second_self.work.application.use_cases.show_thread import ShowThread

_ACTIVE = 3
_LATELY = 5  # messages to look back for a result and a decision


class GlanceAtWork:
    """Tell an agent just enough to know what is going on. BriefAgent tells the rest when it asks."""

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

    def execute(self, folder: str) -> Glance:
        """`folder` is where the agent works."""
        self._catch_up.execute()
        work = self._current.execute()
        told = latest(self._show.execute(work.current.id), _LATELY, asked=160, outcome=160).excerpts
        decided = [decision for excerpt in told for decision in excerpt.decided]
        results = [excerpt.outcome for excerpt in told if excerpt.outcome]
        in_folder = self._threads.execute(with_archive=True, folder=folder)
        here = next((thread for thread in in_folder if thread.id != work.current.id), None)
        last_here = max((thread.last_at for thread in in_folder), default=0.0)
        known = {work.current.id, here.id if here else None}
        return Glance(
            current=in_brief(work.current),
            last_asked=told[-1].asked if told else "",
            last_result=results[-1] if results else "",
            last_decided=decided[-1] if decided else None,
            here=in_brief(here) if here else None,
            active=tuple(in_brief(thread) for thread in work.active if thread.id not in known)[:_ACTIVE],
            open=tuple(self._open_ends.execute(folder)),
            own_commit=next((c for c in self._own_commits.execute(folder) if c.at > last_here), None),
        )
