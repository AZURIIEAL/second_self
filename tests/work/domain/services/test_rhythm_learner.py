import unittest

from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.services.heat import signs
from second_self.work.domain.services.regression import chance
from second_self.work.domain.services.rhythm_learner import learn_rhythm
from second_self.work.domain.services.tracker import track
from tests.work.samples import login, pay


class RhythmLearnerTest(unittest.TestCase):
    def test_it_learns_a_persons_rhythm(self) -> None:
        turns = [login(n) if n % 2 else pay(n) for n in range(1, 120)]
        tracker = track(turns)
        rhythm = learn_rhythm(list(tracker.threads.values()), tracker.tick, [turn.at for turn in turns])
        before = signs(tracker.threads[ThreadId("t1")], tracker.tick - 1)
        self.assertGreater(chance(rhythm.weights, before), 0.9)
