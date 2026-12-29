import unittest

from second_self.work.domain.models.ids import ThreadId, TurnId
from second_self.work.domain.services.tracker import track
from tests.work.samples import login, pay, turn

T1, T2, T3, T4 = (TurnId(f"t{n}") for n in range(1, 5))


class TrackerTest(unittest.TestCase):
    def test_new_work_in_the_same_session_is_a_new_thread(self) -> None:
        placed = track([login(1), login(2), pay(3), pay(4)]).placed
        self.assertEqual(placed[T1], placed[T2])
        self.assertEqual(placed[T3], placed[T4])
        self.assertNotEqual(placed[T1], placed[T3])

    def test_work_is_recognised_in_another_session(self) -> None:
        placed = track([login(1), login(2), pay(3, session="s2"), login(4, session="s3")]).placed
        self.assertEqual(placed[T4], placed[T1])

    def test_short_messages_never_open_new_work(self) -> None:
        turns = [login(1), login(2)] + [turn(n, t) for n, t in enumerate(("continue", "push to main", "yes"), 3)]
        self.assertEqual(len(track(turns).threads), 1)

    def test_a_long_thread_does_not_swallow_its_neighbours(self) -> None:
        turns = [login(n) for n in range(1, 60)] + [pay(60), pay(61)]
        self.assertEqual(len(track(turns).threads), 2)

    def test_projects_do_not_mix(self) -> None:
        other = turn(2, "fix the login form and the session cookie", ["d:/other/login.py"], project="d:/other")
        self.assertEqual(len(track([login(1), other]).threads), 2)

    def test_the_developer_has_the_last_word(self) -> None:
        self.assertEqual(track([login(1), pay(2)], corrections={T2: ThreadId("t1")}).placed[T2], "t1")
