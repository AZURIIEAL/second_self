from collections import defaultdict
from collections.abc import Iterable, Mapping
from pathlib import Path

from second_self.work.domain.models.involvement import EDITED
from second_self.work.domain.services.paths import is_within, normalise_path


class ProjectFinder:
    """Finds the project that was worked on, which is not always the folder that was open."""

    def __init__(self, folders: Iterable[str]) -> None:
        """`folders` are the ones sessions were started in.

        One that only holds other projects (d:/projects) is opened to its children.
        """
        found = {folder for folder in folders if folder}
        for folder in list(found):
            found |= _projects_inside(Path(folder))
        self.roots = tuple(sorted(found, key=lambda root: (-len(root), root)))  # most specific first

    def project_of(self, folder: str, files: Mapping[str, float]) -> str:
        home = self._root_of(folder) or folder
        votes: dict[str, float] = defaultdict(float)
        for path, involvement in files.items():
            votes[self._root_of(path) or home] += involvement
        if votes:
            best = max(votes, key=votes.__getitem__)
            # Only strong evidence moves a turn out of the folder it was typed in.
            if best != home and votes[best] >= 2 * votes.get(home, 0.0) and votes[best] >= EDITED:
                return best
        return home

    def _root_of(self, path: str) -> str | None:
        return next((root for root in self.roots if is_within(path, root)), None)


def _projects_inside(folder: Path) -> set[str]:
    try:
        if not folder.is_dir() or (folder / ".git").exists():
            return set()
        return {normalise_path(str(c)) for c in folder.iterdir() if c.is_dir() and (c / ".git").exists()}
    except OSError:
        return set()
