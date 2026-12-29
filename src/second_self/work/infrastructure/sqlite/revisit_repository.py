import sqlite3

from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.revisit import Revisit
from second_self.work.domain.ports.revisit_repository import RevisitRepository


class SqliteRevisitRepository(RevisitRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def save(self, revisit: Revisit) -> None:
        with self._db:
            self._db.execute("INSERT INTO revisits (thread, at) VALUES (?, ?)", (revisit.thread, revisit.at))

    def all(self) -> list[Revisit]:
        return [Revisit(ThreadId(thread), at) for thread, at in self._db.execute("SELECT thread, at FROM revisits")]
