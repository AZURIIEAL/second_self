import unittest
from collections.abc import Sequence

from second_self.work.domain.models.movement import Movement
from second_self.work.domain.models.rhythm import Rhythm
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.movement_detector import detect_movement
from second_self.work.domain.services.rhythm_learner import PRIOR
from second_self.work.domain.services.tracker import track
from tests.work.samples import login, pay, turn


def movement(turns: Sequence[Turn]) -> Movement:
    tracker = track(turns)
    return detect_movement(list(tracker.threads.values()), tracker.tick, Rhythm(PRIOR, day=10))


class MovementDetectorTest(unittest.TestCase):
    def test_a_short_side_trip_is_a_detour(self) -> None:
        found = movement([login(n) for n in range(1, 7)] + [pay(7)])
        self.assertEqual(found.current.id, "t7")
        self.assertEqual(found.detour_from.id if found.detour_from else None, "t1")

    def test_switching_back_and_forth_is_juggling(self) -> None:
        self.assertEqual(len(movement([login(1), pay(2), login(3), pay(4)]).juggling), 2)

    def test_a_new_topic_is_not_a_detour_from_older_work(self) -> None:
        poem = turn(9, "write a poem about the sea and the many ships that sail across it every single day", session="s9")
        self.assertIsNone(movement([login(n) for n in range(1, 7)] + [pay(7), pay(8), poem]).detour_from)

    def test_work_you_left_is_drifting(self) -> None:
        turns = [login(n) for n in range(1, 7)] + [pay(n) for n in range(7, 20)]
        self.assertEqual([thread.id for thread in movement(turns).drifting], ["t1"])
