import unittest

from evaluation.agreement import Agreement
from evaluation.ranking import ranking
from second_self.work.domain.models.ids import TurnId

A, B, C = TurnId("a"), TurnId("b"), TurnId("c")
TRUTH = {A: "x", B: "x", C: "y"}


class ScoringTest(unittest.TestCase):
    def test_perfect_agreement_is_one(self) -> None:
        self.assertEqual(Agreement.between(TRUTH, TRUTH).score, 1)

    def test_mixing_work_is_impure_and_splitting_it_is_incomplete(self) -> None:
        self.assertLess(Agreement.between({A: "1", B: "1", C: "1"}, TRUTH).pure, 1)
        self.assertLess(Agreement.between({A: "1", B: "2", C: "3"}, TRUTH).complete, 1)

    def test_ranking_rewards_warmth_where_you_returned(self) -> None:
        self.assertEqual(ranking([0.9, 0.1], [True, False]), 1.0)
        self.assertEqual(ranking([0.5, 0.5], [True, False]), 0.5)
