import sqlite3

from second_self.work.domain.models.ids import TurnId
from second_self.work.domain.ports.settled_repository import SettledRepository


class SqliteSettledRepository(SettledRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def save(self, message: TurnId, settled: bool) -> None:
        with self._db:
            if settled:
                self._db.execute("INSERT OR IGNORE INTO settled (message) VALUES (?)", (message,))
            else:
                self._db.execute("DELETE FROM settled WHERE message = ?", (message,))

    def all(self) -> set[TurnId]:
        return {TurnId(message) for (message,) in self._db.execute("SELECT message FROM settled")}
