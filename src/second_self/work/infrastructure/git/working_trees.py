from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Final

from second_self.work.domain.models.changed_file import ChangedFile
from second_self.work.domain.models.working_tree import WorkingTree
from second_self.work.domain.ports.working_trees import WorkingTrees
from second_self.work.domain.services.paths import normalise_path
from second_self.work.infrastructure.git.command import ask_git, repository_of

_AT_ONCE: Final = 8


class GitWorkingTrees(WorkingTrees):
    def look(self, projects: Iterable[str]) -> dict[str, WorkingTree]:
        asked = list(dict.fromkeys(projects))
        with ThreadPoolExecutor(_AT_ONCE) as pool:
            found = pool.map(_look, asked)
        return {project: tree for project, tree in zip(asked, found) if tree is not None}


def _look(project: str) -> WorkingTree | None:
    folder = Path(project)
    if not folder.is_dir():
        return None
    root = repository_of(folder)
    if root is None:
        return WorkingTree()  # without git there is nothing to commit
    answer = ask_git(folder, "status", "--porcelain", "-z", "--no-renames", "--", ".")
    if answer is None:
        return None
    return WorkingTree(tuple(_changed(root / entry[3:]) for entry in answer.split("\0") if entry))


def _changed(file: Path) -> ChangedFile:
    try:
        at = file.stat().st_mtime
    except OSError:
        at = None
    return ChangedFile(normalise_path(str(file)), at)
