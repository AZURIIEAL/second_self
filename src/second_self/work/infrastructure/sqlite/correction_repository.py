import sqlite3
from collections.abc import Sequence

from second_self.work.domain.models.ids import ThreadId, TurnId
from second_self.work.domain.ports.correction_repository import CorrectionRepository


class SqliteCorrectionRepository(CorrectionRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def save(self, turns: Sequence[TurnId], thread: ThreadId, at: float) -> None:
        with self._db:
            self._db.executemany(
                "INSERT OR REPLACE INTO corrections (turn, thread, at) VALUES (?, ?, ?)",
                [(turn, thread, at) for turn in turns],
            )

    def all(self) -> dict[TurnId, ThreadId]:
        rows = self._db.execute("SELECT turn, thread FROM corrections")
        return {TurnId(turn): ThreadId(thread) for turn, thread in rows}
