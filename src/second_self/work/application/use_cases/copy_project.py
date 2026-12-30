from collections.abc import Collection

from second_self.work.application.errors import NoSuchBranch, WorkError
from second_self.work.domain.ports.committed_code import CommittedCode


class CopyProject:
    """A copy of what is committed in a project, for somebody who should not touch the project itself."""

    def __init__(self, code: CommittedCode) -> None:
        self._code = code

    def execute(self, project: str, into: str, branch: str | None = None, without: Collection[str] = ()) -> str | None:
        """Which version was copied, such as 'main at 1a2b3c4'. Nothing when the project is not kept by git."""
        version = self._code.on_branch(project, branch) if branch else self._code.current(project)
        if version is None and branch:
            raise NoSuchBranch(f"There is no branch called {branch}.")
        if version is None:
            return None
        if not self._code.copy(version, into, without):
            raise WorkError("The code could not be copied.")
        return str(version)
