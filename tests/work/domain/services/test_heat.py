import unittest
from collections.abc import Sequence

from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.layer import Layer
from second_self.work.domain.models.mark import Mark
from second_self.work.domain.models.rhythm import Rhythm
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.heat import heat, layer_of, signs
from second_self.work.domain.services.project_grouping import group_by_project
from second_self.work.domain.services.rhythm_learner import PRIOR
from second_self.work.domain.services.tracker import track
from tests.work.samples import DAY, login, pay

RHYTHM = Rhythm(PRIOR, day=10)


def first_thread(turns: Sequence[Turn]) -> tuple[Thread, int]:
    tracker = track(turns)
    return tracker.threads[ThreadId("t1")], tracker.tick


def warmth(turns: Sequence[Turn]) -> float:
    thread, now = first_thread(turns)
    return heat(thread, now, RHYTHM)


class HeatTest(unittest.TestCase):
    def test_a_break_does_not_cool_anything(self) -> None:
        self.assertEqual(warmth([login(1), pay(2, at=120)]), warmth([login(1), pay(2, at=120 + 30 * DAY)]))

    def test_moving_on_cools_and_returning_warms(self) -> None:
        turns = [login(1), login(2)] + [pay(n) for n in range(3, 40)]
        thread, now = first_thread(turns)
        self.assertLess(heat(thread, now, RHYTHM), heat(thread, 4, RHYTHM))
        thread, now = first_thread([*turns, login(40)])
        self.assertEqual(layer_of(thread, now, RHYTHM, Mark()), Layer.ACTIVE)

    def test_unfinished_work_stays_warmer(self) -> None:
        after = [pay(2), pay(3)]
        committed = warmth([login(1, commits=1), *after])
        self.assertGreater(warmth([login(1), *after]), committed)
        self.assertGreater(warmth([login(1, commits=1, tests_failing=True), *after]), committed)

    def test_pins_and_finished_work(self) -> None:
        old, now = first_thread([login(1)] + [pay(n) for n in range(2, 200)])
        self.assertEqual(layer_of(old, now, RHYTHM, Mark()), Layer.ARCHIVE)
        self.assertEqual(layer_of(old, now, RHYTHM, Mark(pinned=True)), Layer.ACTIVE)
        warm, now = first_thread([login(1), pay(2)])
        self.assertNotEqual(layer_of(warm, now, RHYTHM, Mark()), Layer.ARCHIVE)
        self.assertEqual(layer_of(warm, now, RHYTHM, Mark(done_at=90.0)), Layer.ARCHIVE)

    def test_signs_do_not_see_the_future(self) -> None:
        turns = [login(1), pay(2), pay(3), login(4, tests_failing=True)]
        early, _ = first_thread(turns[:3])
        late, _ = first_thread(turns)
        self.assertEqual(signs(early, 3), signs(late, 3))

    def test_a_project_can_be_warm_when_its_tasks_are_not(self) -> None:
        turns = [login(1), login(2), pay(3), pay(4), login(5, project="d:/other", session="s2")]
        tracker = track(turns)
        app = next(p for p in group_by_project(tracker.threads.values()) if p.path == "d:/app")
        self.assertEqual(app.ticks, [1, 2, 3, 4])
        warmest = max(heat(t, tracker.tick, RHYTHM) for t in tracker.threads.values() if t.project == "d:/app")
        self.assertGreater(heat(app, tracker.tick, RHYTHM), warmest)
