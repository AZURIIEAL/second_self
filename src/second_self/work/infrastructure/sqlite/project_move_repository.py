import sqlite3

from second_self.work.domain.ports.project_move_repository import ProjectMoveRepository


class SqliteProjectMoveRepository(ProjectMoveRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def save(self, old: str, new: str) -> None:
        with self._db:
            self._db.execute("DELETE FROM moves WHERE old = ?", (new,))  # it may be moving back
            if old != new:
                self._db.execute("INSERT OR REPLACE INTO moves (old, new) VALUES (?, ?)", (old, new))

    def all(self) -> dict[str, str]:
        return dict(self._db.execute("SELECT old, new FROM moves"))
