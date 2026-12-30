import sqlite3

from second_self.work.domain.models.save_point import SavePoint
from second_self.work.domain.ports.save_point_repository import SavePointRepository


class SqliteSavePointRepository(SavePointRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def save(self, point: SavePoint) -> None:
        with self._db:
            self._db.execute("INSERT INTO save_points (project, at) VALUES (?, ?)", (point.project, point.at))

    def all(self) -> list[SavePoint]:
        return [SavePoint(project, at) for project, at in self._db.execute("SELECT project, at FROM save_points")]
