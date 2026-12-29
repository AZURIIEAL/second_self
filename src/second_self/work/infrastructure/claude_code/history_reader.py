import hashlib
from collections.abc import Iterable
from pathlib import Path

from second_self.work.domain.models.turn import Turn
from second_self.work.domain.ports.history_source import HistorySource
from second_self.work.infrastructure.claude_code.bookmarks import Bookmarks
from second_self.work.infrastructure.claude_code.models.bookmark import Bookmark
from second_self.work.infrastructure.claude_code.project_finder import ProjectFinder
from second_self.work.infrastructure.claude_code.session_reader import SessionReader

_VERSION = 5  # raise it when turns are read differently, so that old history is read again


class ClaudeCodeHistory(HistorySource):
    """The sessions Claude Code keeps on this machine, of which only news is read."""

    def __init__(self, folder: Path, bookmarks: Bookmarks) -> None:
        self._folder = folder
        self._bookmarks = bookmarks
        self._unconfirmed: list[Bookmark] = []

    def read(self) -> list[Turn]:
        known = self._bookmarks.all()
        files = {str(path): path for path in sorted(self._folder.glob("*/*.jsonl"))}
        reader = SessionReader(self._bookmarks.owners())
        # The size and time are taken before reading: whatever is added meanwhile is read next time.
        looks = {name: _look(path) for name, path in files.items()}
        for name, path in files.items():
            if name not in known or looks[name] != (known[name].size, known[name].modified):
                reader.read(name, path)
        projects, reading = self._projects(known.values(), reader)
        stale = [name for name in files if name not in reader.folders and known[name].reading != reading]
        for name in stale:
            reader.read(name, files[name])
        if stale:
            projects, reading = self._projects(known.values(), reader)
        self._unconfirmed = [Bookmark(name, *looks[name], folder, reading) for name, folder in reader.folders.items()]
        return reader.turns(projects)

    def confirm(self) -> None:
        self._bookmarks.save(self._unconfirmed)
        self._unconfirmed = []

    def _projects(self, known: Iterable[Bookmark], reader: SessionReader) -> tuple[ProjectFinder, str]:
        """The known projects, and a short name for reading history with exactly those."""
        projects = ProjectFinder([bookmark.folder for bookmark in known] + list(reader.folders.values()))
        reading = hashlib.sha256("\n".join((str(_VERSION), *projects.roots)).encode()).hexdigest()[:16]
        return projects, reading


def _look(path: Path) -> tuple[int, int]:
    found = path.stat()
    return found.st_size, found.st_mtime_ns
