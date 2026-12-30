from typing import Protocol

from second_self.team.domain.models.task import Task
from second_self.team.domain.ports.reading import Reading


class Answerer(Protocol):
    """An agent that can read, and nothing else: it cannot write, run, ask others or go online."""

    def begin(self, task: Task) -> Reading: ...
