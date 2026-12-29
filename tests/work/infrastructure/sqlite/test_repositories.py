import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from second_self.work.domain.models.ids import ThreadId, TurnId
from second_self.work.domain.models.mark import Mark
from second_self.work.infrastructure.sqlite.correction_repository import SqliteCorrectionRepository
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.mark_repository import SqliteMarkRepository
from second_self.work.infrastructure.sqlite.project_move_repository import SqliteProjectMoveRepository
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository
from tests.work.samples import login, pay


class RepositoriesTest(unittest.TestCase):
    def test_everything_survives_a_restart(self) -> None:
        turns = [login(1, tests_failing=False), pay(2, tests_failing=None)]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "new", "a.db")
            with closing(connect(path)) as db:
                repository = SqliteTurnRepository(db)
                self.assertEqual((repository.save(turns), repository.save(turns)), (2, 0))
                SqliteCorrectionRepository(db).save([TurnId("t2")], ThreadId("t1"), at=5.0)
                SqliteMarkRepository(db).save(ThreadId("t1"), Mark("Login", pinned=True))
            with closing(connect(path)) as db:
                self.assertEqual(SqliteTurnRepository(db).all(), turns)
                self.assertEqual(SqliteCorrectionRepository(db).all(), {"t2": "t1"})
                self.assertEqual(SqliteMarkRepository(db).all(), {"t1": Mark("Login", pinned=True)})

    def test_a_folder_can_move_back(self) -> None:
        with closing(connect(Path(":memory:"))) as db:
            moves = SqliteProjectMoveRepository(db)
            moves.save("d:/app", "d:/shop")
            moves.save("d:/shop", "d:/app")
            self.assertEqual(moves.all(), {"d:/shop": "d:/app"})
