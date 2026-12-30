from collections.abc import Iterable
from typing import Protocol

from second_self.work.domain.models.working_tree import WorkingTree


class WorkingTrees(Protocol):
    """Knows what is changed on the disk and not committed."""

    def look(self, projects: Iterable[str]) -> dict[str, WorkingTree]:
        """By project. One that could not be read is left out, since nothing is known about it."""
        ...
