from collections.abc import Collection
from typing import Protocol

from second_self.work.domain.models.version import Version


class CommittedCode(Protocol):
    """What is committed in a project. What is only in the folder is left alone."""

    def current(self, project: str) -> Version | None:
        """What the folder is on. Nothing when the project is not kept by git."""
        ...

    def on_branch(self, project: str, branch: str) -> Version | None: ...

    def copy(self, version: Version, into: str, without: Collection[str]) -> bool:
        """Put the files in the folder `into`. `without` are folders to leave out. False when it failed."""
        ...
