import unittest

from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.thread import Thread
from tests.work.samples import LOGIN, login, turn


class ThreadTest(unittest.TestCase):
    def test_it_is_named_after_its_clearest_early_message(self) -> None:
        thread = Thread(id=ThreadId("t1"), project="d:/app")
        for tick, said in enumerate((turn(1, "okay"), login(2)), 1):
            thread.add(said, tick, memory=0.8)
        self.assertEqual(thread.own_name, LOGIN)

    def test_work_is_unfinished_until_it_is_committed(self) -> None:
        thread = Thread(id=ThreadId("t1"), project="d:/app")
        thread.add(login(1), 1, memory=0.8)
        self.assertTrue(thread.has_loose_ends())
        thread.add(login(2, commits=1), 2, memory=0.8)
        self.assertFalse(thread.has_loose_ends())
        self.assertTrue(thread.has_loose_ends(until=1))
