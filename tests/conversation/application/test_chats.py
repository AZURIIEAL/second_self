import unittest
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from itertools import count

from second_self.conversation.application.chat_maker import ChatMaker
from second_self.conversation.application.errors import ConversationError
from second_self.conversation.application.open_chats import OpenChats
from second_self.conversation.application.use_cases.close_chat import CloseChat
from second_self.conversation.application.use_cases.continue_chat import ContinueChat
from second_self.conversation.application.use_cases.decide_request import DecideRequest
from second_self.conversation.application.use_cases.end_chats import EndChats
from second_self.conversation.application.use_cases.follow_chat import FollowChat
from second_self.conversation.application.use_cases.say_in_chat import SayInChat
from second_self.conversation.application.use_cases.see_chats import SeeChats
from second_self.conversation.application.use_cases.start_chat import StartChat
from second_self.conversation.application.use_cases.stop_chat import StopChat
from second_self.conversation.application.use_cases.switch_mode import SwitchMode
from second_self.conversation.domain.models.answer import Answer
from second_self.conversation.domain.models.ids import RequestId, SessionId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.models.past_session import PastSession
from second_self.conversation.domain.models.question import Question
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.said import Said
from tests.conversation.fakes import AnyFolder, FakeAssistant, FixedSessions

PAST = PastSession(SessionId("old"), "d:/shop", "The login", (Said("Fix the login"), Answer("Done.")))


class ChatsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.claude = FakeAssistant()
        self.elsewhere: frozenset[str] = frozenset()
        time: Iterator[int] = count(1)
        self.chats = chats = OpenChats()
        maker = ChatMaker(chats, self.claude, lambda: self.elsewhere, lambda: float(next(time)))
        sessions = FixedSessions(PAST, PastSession(SessionId("lost"), "d:/gone", "", ()))
        self.start = StartChat(maker, AnyFolder(), chats)
        self.resume = ContinueChat(maker, AnyFolder(), chats, sessions)
        self.say, self.stop, self.decide = SayInChat(chats), StopChat(chats), DecideRequest(chats)
        self.switch, self.close, self.see = SwitchMode(chats), CloseChat(chats), SeeChats(chats)
        self.follow = FollowChat(chats, patience=5.0)

    def test_a_chat_from_start_to_end(self) -> None:
        chat = self.start.execute("d:/shop", "auto", "Hello")
        self.assertEqual((chat.name, chat.state, chat.mode), ("Hello", "working", "auto"))
        self.assertEqual(self.claude.opened, [("d:/shop", Mode.AUTO, None, False)])
        line = self.claude.lines[0]
        line.claude.began(SessionId("new"))
        line.claude.answered("Hi")
        line.claude.finished("")
        news = self.follow.execute(chat.id, 0)
        self.assertEqual([(entry.kind, entry.text) for entry in news.entries], [("said", "Hello"), ("answer", "Hi")])
        self.assertEqual((news.chat.state, news.chat.session), ("idle", "new"))
        self.say.execute(chat.id, "More")
        self.assertEqual(line.heard, ["Hello", "More"])
        self.close.execute(chat.id)
        self.assertTrue(line.closed)
        self.assertEqual(self.see.execute(), [])
        with self.assertRaises(ConversationError):
            self.say.execute(chat.id, "Anybody?")

    def test_who_follows_hears_it_at_once(self) -> None:
        chat = self.start.execute("d:/shop", "auto", "Hello")
        seen = self.follow.execute(chat.id, 0).version
        with ThreadPoolExecutor(1) as pool:
            waiting = pool.submit(self.follow.execute, chat.id, seen)
            self.claude.lines[0].claude.answered("Hi")
            self.assertEqual([entry.text for entry in waiting.result(timeout=2).entries], ["Hi"])
        impatient = FollowChat(self.chats, patience=0.01)
        self.assertEqual(impatient.execute(chat.id, waiting.result().version).entries, ())

    def test_an_earlier_conversation_goes_on(self) -> None:
        chat = self.resume.execute("old", "ask")
        self.assertEqual((chat.name, chat.state), ("The login", "idle"))
        self.assertEqual(self.claude.opened, [])  # looking costs nothing
        self.assertEqual(self.resume.execute("old", "ask").id, chat.id)
        self.say.execute(chat.id, "And now?")
        self.assertEqual(self.claude.opened, [("d:/shop", Mode.ASK, "old", False)])
        self.assertEqual([entry.text for entry in self.follow.execute(chat.id, 0).entries], ["Fix the login", "Done.", "And now?"])

    def test_it_goes_on_as_a_copy_when_it_is_open_elsewhere(self) -> None:
        chat = self.resume.execute("old", "auto")
        self.elsewhere = frozenset({"old"})
        self.say.execute(chat.id, "And now?")
        self.assertTrue(self.claude.opened[0][3])
        self.assertIn("note", [entry.kind for entry in self.follow.execute(chat.id, 0).entries])

    def test_what_cannot_be_continued_is_explained(self) -> None:
        for session in ("unknown", "lost"):
            with self.subTest(session), self.assertRaises(ConversationError):
                self.resume.execute(session, "auto")
        for folder, mode in (("d:/gone", "auto"), ("d:/shop", "everything")):
            with self.subTest(folder), self.assertRaises(ConversationError):
                self.start.execute(folder, mode, "Hello")
        self.assertEqual(self.see.execute(), [])

    def test_a_request_is_decided_once(self) -> None:
        chat = self.start.execute("d:/shop", "ask", "Change it")
        line = self.claude.lines[0]
        line.claude.asked(Request(RequestId("r1"), "Edit shop.py", can_remember=True))
        self.assertEqual(self.see.execute()[0].state, "waiting")
        self.decide.allow(chat.id, "r1", {}, remember=True)
        with self.assertRaises(ConversationError):
            self.decide.refuse(chat.id, "r1", "")
        line.claude.asked(Request(RequestId("r2"), "Run it"))
        self.decide.refuse(chat.id, "r2", "use tea.py")
        self.assertEqual(line.heard[1:], [("r1", {}, True), ("r2", "The developer said no: use tea.py")])

    def test_every_question_needs_an_answer(self) -> None:
        chat = self.start.execute("d:/shop", "auto", "Ask me")
        line = self.claude.lines[0]
        line.claude.asked(Request(RequestId("r1"), "?", questions=(Question("Tea?", (), several=False),)))
        with self.assertRaises(ConversationError):
            self.decide.allow(chat.id, "r1", {}, remember=False)
        self.decide.allow(chat.id, "r1", {"Tea?": "Green"}, remember=False)
        self.assertEqual(line.heard[-1], ("r1", {"Tea?": "Green"}, False))

    def test_when_claude_ends_the_next_message_goes_on(self) -> None:
        chat = self.start.execute("d:/shop", "auto", "Hello")
        first = self.claude.lines[0]
        first.claude.began(SessionId("new"))
        first.claude.hung_up("Out of memory")
        news = self.follow.execute(chat.id, 0)
        self.assertEqual((news.chat.state, news.entries[-1].text), ("idle", "Out of memory"))
        self.switch.execute(chat.id, "plan")
        self.say.execute(chat.id, "Again")
        self.assertEqual(self.claude.opened[-1], ("d:/shop", Mode.PLAN, "new", False))
        first.claude.answered("From the grave")
        self.assertNotIn("From the grave", [entry.text for entry in self.follow.execute(chat.id, 0).entries])

    def test_stop_and_mode_reach_claude(self) -> None:
        chat = self.start.execute("d:/shop", "auto", "Hello")
        self.switch.execute(chat.id, "ask")
        self.stop.execute(chat.id)
        self.assertEqual(self.claude.lines[0].heard, ["Hello", Mode.ASK, "stop"])

    def test_only_a_few_lines_stay_open_without_need(self) -> None:
        ids = [self.start.execute("d:/shop", "auto", str(n)).id for n in range(5)]
        for line in self.claude.lines[:4]:  # the last one still works
            line.claude.finished("")
        self.say.execute(ids[3], "More")
        self.assertEqual([line.closed for line in self.claude.lines], [True, False, False, False, False])
        texts = [entry.kind for entry in self.follow.execute(ids[0], 0).entries]
        self.assertEqual(texts, ["said"])  # it was closed quietly, and stays on the list
        EndChats(self.chats).execute()
        self.assertTrue(all(line.closed for line in self.claude.lines))


if __name__ == "__main__":
    unittest.main()
