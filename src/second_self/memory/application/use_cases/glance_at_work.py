from second_self.memory.application.dto.glance import Glance
from second_self.memory.application.telling import in_brief, latest
from second_self.work.application.use_cases.list_threads import ListThreads
from second_self.work.application.use_cases.see_current_work import SeeCurrentWork
from second_self.work.application.use_cases.show_thread import ShowThread
from second_self.work.application.use_cases.sync_history import SyncHistory

_ACTIVE = 3
_LATELY = 5  # messages to look back for a result and a decision


class GlanceAtWork:
    """Tell an agent just enough to know what is going on. BriefAgent tells the rest when it asks."""

    def __init__(self, sync: SyncHistory, current: SeeCurrentWork, threads: ListThreads, show: ShowThread) -> None:
        self._sync = sync
        self._current = current
        self._threads = threads
        self._show = show

    def execute(self, folder: str) -> Glance:
        """`folder` is where the agent works."""
        self._sync.execute()
        work = self._current.execute()
        told = latest(self._show.execute(work.current.id), _LATELY, asked=160, outcome=160).excerpts
        decided = [decision for excerpt in told for decision in excerpt.decided]
        results = [excerpt.outcome for excerpt in told if excerpt.outcome]
        in_folder = self._threads.execute(with_archive=True, folder=folder)
        here = next((thread for thread in in_folder if thread.id != work.current.id), None)
        known = {work.current.id, here.id if here else None}
        return Glance(
            current=in_brief(work.current),
            last_asked=told[-1].asked if told else "",
            last_result=results[-1] if results else "",
            last_decided=decided[-1] if decided else None,
            here=in_brief(here) if here else None,
            active=tuple(in_brief(thread) for thread in work.active if thread.id not in known)[:_ACTIVE],
        )
