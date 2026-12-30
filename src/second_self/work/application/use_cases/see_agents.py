from second_self.work.application.dto.agent_at_work import AgentAtWork
from second_self.work.application.dto.thread_summary import ThreadSummary
from second_self.work.application.errors import NothingRemembered
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.summaries import summarise_thread
from second_self.work.domain.models.ids import SessionId
from second_self.work.domain.models.running_agent import RunningAgent
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.ports.agent_watcher import AgentWatcher
from second_self.work.domain.services.paths import normalise_path


class SeeAgents:
    """Which agents are running, and what is each of them on? Those at work come first."""

    def __init__(self, watcher: AgentWatcher, pictures: PictureReader) -> None:
        self._watcher = watcher
        self._pictures = pictures

    def execute(self) -> list[AgentAtWork]:
        agents = sorted(self._watcher.running(), key=lambda agent: (not agent.working, -agent.since))
        latest = self._latest_of({agent.session for agent in agents})
        return [_at_work(agent, *latest.get(agent.session, (None, None))) for agent in agents]

    def _latest_of(self, sessions: set[SessionId]) -> dict[SessionId, tuple[Turn, ThreadSummary]]:
        """The last thing asked in each session, and the piece of work it belongs to."""
        try:
            picture = self._pictures.read()
        except NothingRemembered:
            return {}
        asked = [(turn, thread) for thread in picture.threads for turn in thread.turns if turn.session in sessions]
        in_order = sorted(asked, key=lambda pair: pair[0].at)
        return {turn.session: (turn, summarise_thread(picture, thread)) for turn, thread in in_order}


def _at_work(agent: RunningAgent, turn: Turn | None, thread: ThreadSummary | None) -> AgentAtWork:
    return AgentAtWork(
        session=agent.session,
        project=turn.project if turn else normalise_path(agent.folder),
        working=agent.working,
        since=agent.since,
        doing=agent.doing,
        helpers=agent.helpers,
        asked=turn.text if turn else "",
        thread=thread.id if thread else None,
        thread_name=thread.name if thread else "",
    )
