from typing import Protocol

from second_self.work.domain.models.running_agent import RunningAgent


class AgentWatcher(Protocol):
    """Knows which agents are running."""

    def running(self) -> list[RunningAgent]:
        """Every agent that is open at this moment."""
        ...
