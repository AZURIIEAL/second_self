import sqlite3
from collections.abc import Sequence

from second_self.work.domain.models.turn import Turn
from second_self.work.domain.ports.turn_repository import TurnRepository
from second_self.work.infrastructure.sqlite.turn_row import TurnRow

_COLUMNS = ", ".join(TurnRow._fields)
_VALUES = ", ".join("?" for _ in TurnRow._fields)


class SqliteTurnRepository(TurnRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def save(self, turns: Sequence[Turn]) -> int:
        before = self._count()
        with self._db:
            self._db.executemany(
                f"INSERT OR REPLACE INTO turns ({_COLUMNS}) VALUES ({_VALUES})", [TurnRow.from_turn(t) for t in turns]
            )
        return self._count() - before

    def all(self) -> list[Turn]:
        return [TurnRow(*row).to_turn() for row in self._db.execute(f"SELECT {_COLUMNS} FROM turns ORDER BY at, id")]

    def _count(self) -> int:
        count: int = self._db.execute("SELECT count(*) FROM turns").fetchone()[0]
        return count
