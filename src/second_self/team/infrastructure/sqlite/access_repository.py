import sqlite3

from second_self.team.domain.ports.access_repository import AccessRepository


class SqliteAccessRepository(AccessRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def lock(self, project: str, at: float) -> None:
        with self._db:
            self._db.execute("INSERT OR IGNORE INTO locks (project, at) VALUES (?, ?)", (project, at))

    def unlock(self, project: str) -> None:
        with self._db:
            self._db.execute("DELETE FROM locks WHERE project = ?", (project,))

    def locked(self) -> set[str]:
        return {project for (project,) in self._db.execute("SELECT project FROM locks")}
