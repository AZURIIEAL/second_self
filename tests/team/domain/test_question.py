import unittest

from second_self.team.domain.models.answer import Answer
from second_self.team.domain.models.direction import Direction
from second_self.team.domain.models.ids import MemberId, QuestionId
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.question_state import QuestionState
from second_self.team.domain.models.refusal import Refusal
from second_self.team.domain.models.step import Step


def question(direction: Direction = Direction.IN) -> Question:
    return Question(
        id=QuestionId("q1"), at=100.0, direction=direction, member=MemberId("m1"), person="Sam", project="d:/app", text="How?"
    )


class QuestionTest(unittest.TestCase):
    def test_what_it_looks_at_is_kept_once(self) -> None:
        asked = question()
        for step in (Step("Reading a.py", "a.py"), Step("Searching"), Step("Reading a.py", "a.py"), Step("Reading b.py", "b.py")):
            asked.look(step)
        self.assertEqual((asked.doing, asked.looked), ("Reading b.py", ("a.py", "b.py")))

    def test_an_answer_goes_out_or_waits_for_the_developer(self) -> None:
        for known, first_ask_me, state, needs in (
            (True, False, QuestionState.ANSWERED, False),
            (True, True, QuestionState.PREPARED, True),
            (False, False, QuestionState.UNSURE, True),
            (False, True, QuestionState.PREPARED, True),
        ):
            with self.subTest(known=known, first_ask_me=first_ask_me):
                asked = question()
                asked.look(Step("Writing the answer"))
                asked.settle(Answer("So.", known, ("t1", "t2"), 50), 112.0, first_ask_me)
                self.assertEqual((asked.state, asked.needs_developer, asked.doing), (state, needs, ""))
                self.assertEqual((asked.seconds, asked.tokens, asked.thread), (12.0, 50, "t1"))

    def test_only_what_is_not_answered_yet_can_be_answered_by_hand(self) -> None:
        asked = question()
        self.assertFalse(asked.can_be_answered_by_hand)
        asked.settle(Answer("I think so.", False, (), 1), 101.0, False)
        self.assertTrue(asked.can_be_answered_by_hand)
        asked.answer_by_hand("Yes.")
        self.assertEqual((asked.state, asked.by_hand, asked.can_be_answered_by_hand), (QuestionState.ANSWERED, True, False))
        self.assertTrue(asked.can_be_corrected)

    def test_a_prepared_answer_that_is_sent_as_it_is_stays_the_agents(self) -> None:
        asked = question()
        asked.settle(Answer("So.", True, (), 1), 101.0, True)
        asked.answer_by_hand("So.")
        self.assertFalse(asked.by_hand)

    def test_a_question_of_your_own_never_waits_for_you(self) -> None:
        asked = question(Direction.OUT)
        asked.hear(QuestionState.WAITING, "", ())
        self.assertFalse(asked.needs_developer or asked.can_be_answered_by_hand or asked.can_be_corrected or asked.is_open)

    def test_a_refusal_tells_why_here_and_something_else_there(self) -> None:
        asked = question()
        asked.refuse(Refusal.LOCKED, "There is no such project.")
        self.assertEqual((asked.state, asked.why, asked.answer), (QuestionState.REFUSED, "locked", "There is no such project."))
