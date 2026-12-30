import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path

from second_self.work.domain.models.ids import ThreadId, TurnId
from second_self.work.domain.models.mark import Mark
from second_self.work.domain.models.revisit import Revisit
from second_self.work.domain.models.save_point import SavePoint
from second_self.work.infrastructure.sqlite.correction_repository import SqliteCorrectionRepository
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.mark_repository import SqliteMarkRepository
from second_self.work.infrastructure.sqlite.project_move_repository import SqliteProjectMoveRepository
from second_self.work.infrastructure.sqlite.revisit_repository import SqliteRevisitRepository
from second_self.work.infrastructure.sqlite.save_point_repository import SqliteSavePointRepository
from second_self.work.infrastructure.sqlite.settled_repository import SqliteSettledRepository
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository
from tests.work.samples import login, pay


class RepositoriesTest(unittest.TestCase):
    def test_everything_survives_a_restart(self) -> None:
        turns = [replace(login(1, tests_failing=False), until=90.0), pay(2, tests_failing=None)]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "new", "a.db")
            with closing(connect(path)) as db:
                repository = SqliteTurnRepository(db)
                self.assertEqual((repository.save(turns), repository.save(turns)), (2, 0))
                SqliteCorrectionRepository(db).save([TurnId("t2")], ThreadId("t1"), at=5.0)
                SqliteMarkRepository(db).save(ThreadId("t1"), Mark("Login", pinned=True))
                SqliteRevisitRepository(db).save(Revisit(ThreadId("t1"), 5.0))
                SqliteSavePointRepository(db).save(SavePoint("d:/app", 5.0))
                for message, settled in (("t1", True), ("t2", True), ("t2", True), ("t1", False)):
                    SqliteSettledRepository(db).save(TurnId(message), settled)
            with closing(connect(path)) as db:
                self.assertEqual(SqliteTurnRepository(db).all(), turns)
                self.assertEqual(SqliteCorrectionRepository(db).all(), {"t2": "t1"})
                self.assertEqual(SqliteMarkRepository(db).all(), {"t1": Mark("Login", pinned=True)})
                self.assertEqual(SqliteRevisitRepository(db).all(), [Revisit(ThreadId("t1"), 5.0)])
                self.assertEqual(SqliteSavePointRepository(db).all(), [SavePoint("d:/app", 5.0)])
                self.assertEqual(SqliteSettledRepository(db).all(), {"t2"})

    def test_a_folder_can_move_back(self) -> None:
        with closing(connect(Path(":memory:"))) as db:
            moves = SqliteProjectMoveRepository(db)
            moves.save("d:/app", "d:/shop")
            moves.save("d:/shop", "d:/app")
            self.assertEqual(moves.all(), {"d:/shop": "d:/app"})

    def test_a_database_from_stage_1_is_brought_up_to_date(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "a.db")
            with closing(sqlite3.connect(path)) as old:
                old.executescript("""
                    CREATE TABLE turns (
                        id TEXT PRIMARY KEY, session TEXT NOT NULL, at REAL NOT NULL, project TEXT NOT NULL,
                        branch TEXT NOT NULL, text TEXT NOT NULL, files TEXT NOT NULL, commits INTEGER NOT NULL,
                        merged INTEGER NOT NULL, tests_failing INTEGER, reply TEXT NOT NULL, title TEXT NOT NULL
                    );
                    INSERT INTO turns VALUES ('t1', 's1', 60.0, 'd:/app', '', 'hello', '{"a.py": 1.0, "b.py": 0.2}', 0, 0, NULL, 'hi', '');
                """)
            for _ in range(2):  # opening it again changes nothing
                with closing(connect(path)) as db:
                    self.assertEqual([(t.text, t.outcome, t.changed) for t in SqliteTurnRepository(db).all()], [("hello", "", ("a.py",))])

    def test_several_agents_can_start_at_the_same_moment(self) -> None:
        def start(path: Path) -> int:
            with closing(connect(path)) as db:
                return len(SqliteTurnRepository(db).all())

        with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(8) as agents:
            for attempt in range(5):
                path = Path(folder, f"{attempt}.db")
                self.assertEqual(list(agents.map(start, [path] * 8)), [0] * 8)
