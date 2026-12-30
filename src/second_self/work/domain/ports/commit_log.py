from collections.abc import Mapping
from typing import Protocol

from second_self.work.domain.models.commit import Commit


class CommitLog(Protocol):
    """Knows what the developer committed, whoever typed the command."""

    def since(self, moments: Mapping[str, float]) -> dict[str, list[Commit]]:
        """By project, each from its own moment on. Commits by other people are left out."""
        ...
