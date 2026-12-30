from second_self.work.domain.ports.agent_watcher import AgentWatcher


class SeeRunningSessions:
    """Which conversations are open on this machine right now? Asks nothing of the memory."""

    def __init__(self, watcher: AgentWatcher) -> None:
        self._watcher = watcher

    def execute(self) -> frozenset[str]:
        return frozenset(agent.session for agent in self._watcher.running())
