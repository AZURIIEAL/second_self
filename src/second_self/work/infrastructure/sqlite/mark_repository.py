import sqlite3

from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.mark import Mark
from second_self.work.domain.ports.mark_repository import MarkRepository


class SqliteMarkRepository(MarkRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def save(self, thread: ThreadId, mark: Mark) -> None:
        with self._db:
            self._db.execute(
                "INSERT OR REPLACE INTO marks (thread, name, pinned, done_at) VALUES (?, ?, ?, ?)",
                (thread, mark.name, mark.pinned, mark.done_at),
            )

    def all(self) -> dict[ThreadId, Mark]:
        rows = self._db.execute("SELECT thread, name, pinned, done_at FROM marks")
        return {ThreadId(thread): Mark(name, bool(pinned), done_at) for thread, name, pinned, done_at in rows}
