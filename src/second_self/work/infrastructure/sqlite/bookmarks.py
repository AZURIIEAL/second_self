import sqlite3
from collections.abc import Iterable

from second_self.work.infrastructure.claude_code.bookmarks import Bookmarks
from second_self.work.infrastructure.claude_code.models.bookmark import Bookmark


class SqliteBookmarks(Bookmarks):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def all(self) -> dict[str, Bookmark]:
        rows = self._db.execute("SELECT path, size, modified, folder, reading FROM bookmarks")
        return {row[0]: Bookmark(*row) for row in rows}

    def save(self, bookmarks: Iterable[Bookmark]) -> None:
        with self._db:
            self._db.executemany(
                "INSERT OR REPLACE INTO bookmarks (path, size, modified, folder, reading) VALUES (?, ?, ?, ?, ?)",
                [(b.path, b.size, b.modified, b.folder, b.reading) for b in bookmarks],
            )

    def owners(self) -> dict[str, str]:
        return dict(self._db.execute("SELECT id, session FROM turns"))
