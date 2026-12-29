import unittest

from second_self.work.domain.services.paths import normalise_path
from second_self.work.domain.services.relocation import relocate
from tests.work.samples import login, turn


class RelocationTest(unittest.TestCase):
    def test_a_folder_that_moved_twice_is_followed(self) -> None:
        turns = [login(1), turn(2, "hello", ["d:/app2/x.py"], project="d:/app2")]
        found = relocate(turns, {"d:/app": "d:/shop", "d:/shop": "d:/store"})
        self.assertEqual(
            [(t.project, sorted(t.files)[0]) for t in found],
            [("d:/store", "d:/store/login.py"), ("d:/app2", "d:/app2/x.py")],
        )

    def test_one_place_has_one_path(self) -> None:
        for path in ("D:\\App\\a.py", "/d/app/a.py", '"d:/app/a.py"'):
            self.assertEqual(normalise_path(path), "d:/app/a.py")
