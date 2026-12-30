import unittest

from second_self.conversation.domain.models.answer import Answer
from second_self.conversation.domain.models.chat import Chat
from second_self.conversation.domain.models.chat_state import ChatState
from second_self.conversation.domain.models.ids import ChatId, RequestId, SessionId, StepId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.models.note import Note
from second_self.conversation.domain.models.question import Question
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.said import Said
from second_self.conversation.domain.models.step import Step
from second_self.conversation.domain.models.step_state import StepState
from second_self.conversation.domain.models.verdict import Verdict

ASKED = Request(RequestId("r1"), "Edit shop.py")


class ChatTest(unittest.TestCase):
    def setUp(self) -> None:
        self.chat = Chat(ChatId("c1"), "d:/shop", Mode.AUTO, at=1.0)

    def test_the_first_message_gives_it_a_name(self) -> None:
        self.chat.say("Fix the login\nIt fails twice", 2.0)
        self.chat.say("And the logout", 3.0)
        self.assertEqual((self.chat.name, self.chat.last_at), ("Fix the login", 3.0))

    def test_an_answer_grows_while_it_is_written(self) -> None:
        self.chat.say("Hello", 2.0)
        for piece in ("Good ", "morn"):
            self.chat.wrote(piece)
        self.assertEqual(self.chat.entries[-1], Answer("Good morn"))
        self.chat.say("Quick!", 3.0)  # in the middle of the answer
        self.chat.wrote("ing")
        self.chat.answered("Good morning.")
        self.chat.wrote("Second")
        self.assertEqual(self.chat.entries, (Said("Hello"), Answer("Good morning."), Said("Quick!"), Answer("Second")))

    def test_only_what_is_new_is_told(self) -> None:
        self.chat.say("Hello", 2.0)
        self.chat.step_began(Step(StepId("s1"), "Read shop.py"))
        seen = self.chat.version
        self.assertEqual(self.chat.news_since(seen), [])
        self.chat.answered("Hi")
        self.chat.step_ended(StepId("s1"), "x = 1", failed=False)
        news = self.chat.news_since(seen)
        self.assertEqual(news, [(1, Step(StepId("s1"), "Read shop.py", output="x = 1", state=StepState.DONE)), (2, Answer("Hi"))])

    def test_whose_turn_it_is(self) -> None:
        self.assertIs(self.chat.state, ChatState.IDLE)
        self.chat.say("Change the price", 2.0)
        self.assertIs(self.chat.state, ChatState.WORKING)
        self.chat.asked(ASKED)
        self.assertIs(self.chat.state, ChatState.WAITING)
        self.chat.say("Hurry", 3.0)  # that does not answer the request
        self.assertIs(self.chat.state, ChatState.WAITING)
        self.chat.allow(ASKED.id, {})
        self.assertIs(self.chat.state, ChatState.WORKING)
        self.chat.finished("", 4.0)
        self.assertIs(self.chat.state, ChatState.IDLE)
        self.chat.began(SessionId("x"))  # a message that came at the last moment
        self.assertIs(self.chat.state, ChatState.WORKING)

    def test_two_requests_need_two_decisions(self) -> None:
        self.chat.asked(ASKED)
        self.chat.asked(Request(RequestId("r2"), "Edit tea.py"))
        self.chat.refuse(ASKED.id)
        self.assertIs(self.chat.state, ChatState.WAITING)
        self.assertIsNone(self.chat.request(ASKED.id))
        self.chat.allow(RequestId("r2"), {})
        self.assertIs(self.chat.state, ChatState.WORKING)

    def test_answers_stay_with_their_questions(self) -> None:
        asked = Request(RequestId("r1"), "?", questions=(Question("Tea?", (), several=False),))
        self.assertTrue(asked.lacks({"Coffee?": "yes"}))
        self.assertFalse(asked.lacks({"Tea?": "yes"}))
        self.chat.asked(asked)
        self.chat.allow(asked.id, {"Tea?": "yes"})
        entry = self.chat.entries[-1]
        assert isinstance(entry, Request)
        self.assertEqual((entry.verdict, entry.questions[0].picked), (Verdict.ALLOWED, "yes"))

    def test_stopping_is_not_a_failure(self) -> None:
        self.chat.say("Run it", 2.0)
        for id in ("s1", "s2"):
            self.chat.step_began(Step(StepId(id), "Run"))
        self.chat.asked(ASKED)
        self.chat.stop()
        self.chat.step_ended(StepId("s1"), "rejected", failed=True)
        self.chat.finished("Claude stopped because of an error.", 3.0)
        one, two, request, note = self.chat.entries[1:]
        assert isinstance(one, Step) and isinstance(two, Step) and isinstance(request, Request)
        self.assertEqual((one.state, two.state, request.verdict), (StepState.STOPPED, StepState.STOPPED, Verdict.WITHDRAWN))
        self.assertEqual(note, Note("You stopped it here."))
        self.chat.stop()  # nothing is going on any more, so the next turn was not stopped
        self.chat.say("Again", 4.0)
        self.chat.finished("", 5.0)
        self.assertEqual(self.chat.entries[-1], Said("Again"))

    def test_a_problem_is_said_once(self) -> None:
        self.chat.answered("You have reached your limit.")
        self.chat.finished("You have reached your limit.", 2.0)
        self.assertEqual(self.chat.entries, (Answer("You have reached your limit."),))
        self.chat.finished("The connection was lost.", 3.0)
        self.assertEqual(self.chat.entries[-1], Note("The connection was lost."))


if __name__ == "__main__":
    unittest.main()
