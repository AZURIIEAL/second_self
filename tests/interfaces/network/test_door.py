import json
import socket
import ssl
import unittest
from contextlib import closing
from threading import Thread
from time import monotonic

from second_self.team.application.use_cases.find_key import INVITED
from second_self.team.domain.models.direction import Direction
from second_self.team.domain.models.ids import QuestionId
from second_self.team.domain.models.question import Question
from second_self.team.domain.services.invitation_code import read_code
from second_self.team.infrastructure.network.secure_line import call
from second_self.work.infrastructure.sqlite.database import connect
from tests.team.computer import HERE, Computer, join, on_this_computer, start_group
from tests.work.samples import login, turn


class DoorTest(unittest.TestCase):
    """What somebody gets who does not play by the rules."""

    def setUp(self) -> None:
        on_this_computer(self)
        self.abe, self.sam = Computer(self, [login(1)]), Computer(self)
        start_group(self.abe)
        join(self.abe, self.sam, "Sam")
        with closing(connect(self.sam.folder / "memory.db")) as database:
            self.who, self.key = database.execute("SELECT id, key FROM members").fetchone()

    def say(self, message: object, who: str = "", key: bytes = b"") -> list[object]:
        """Everything that comes back, one message on each line."""
        line = message if isinstance(message, bytes) else json.dumps(message).encode() + b"\n"
        with call(HERE, self.abe.port, who or self.who, key or self.key, 5) as open_line, open_line.makefile("rb") as back:
            open_line.sendall(line)
            return [json.loads(answer) for answer in back]

    def test_only_who_has_the_key_gets_in(self) -> None:
        reasons = set()
        for who, key in ((self.who, b"x" * 32), ("f" * 32, self.key), (INVITED, self.key), ("", b"")):
            with self.subTest(who), self.assertRaises(ssl.SSLError) as refused:
                call(HERE, self.abe.port, who, key, 5).close()
            reasons.add(refused.exception.reason)
        self.assertEqual(len(reasons), 1)  # nobody can tell a wrong name from a wrong key

    def test_nothing_is_said_to_who_does_not_encrypt(self) -> None:
        for first in (b"GET / HTTP/1.1\r\nHost: x\r\n\r\n", b'{"what": "greet"}\n', b"\x00" * 50):
            with self.subTest(first), socket.create_connection((HERE, self.abe.port), 5) as line:
                line.sendall(first)
                back = b""
                try:
                    while part := line.recv(1000):
                        back += part
                except ConnectionError:
                    pass
                self.assertNotIn(b"Abe", back)
                self.assertLess(len(back), 20)  # at most that this is not how to begin

    def test_an_old_way_to_encrypt_is_refused(self) -> None:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        with socket.create_connection((HERE, self.abe.port), 5) as line, self.assertRaises(ssl.SSLError):
            context.wrap_socket(line)

    def test_who_only_has_a_code_can_only_join(self) -> None:
        with self.abe.team() as team:
            team.invite.execute()
        view = self.abe.see().invitation
        assert view
        invitation = read_code(view.code, 0)
        assert invitation
        asked = {"id": "1", "project": "app", "question": "What is there?"}
        hello = {"name": "Eve", "computer": "PC", "port": 1, "projects": [], "rule": "itself"}
        for message in ({"what": "ask", "asked": asked}, {"what": "greet", "hello": hello}, {"what": "part"}, {"what": "received", "letters": []},
                        {"what": "look"}, {"what": "chat", "work": "t1"}, {"what": "search", "words": "login"}):  # fmt: skip
            with self.subTest(message):
                self.assertEqual(self.say(message, INVITED, invitation.secret), [{"error": "That is not something to ask here."}])
        self.assertEqual(self.abe.agent.tasks, [])
        self.assertIsNotNone(self.abe.see().invitation)

    def test_looking_shows_what_is_open_and_nothing_more(self) -> None:
        self.abe.remember([turn(2, "my letter", project="d:/cv", reply="Written")])
        self.abe.lock("d:/cv")
        (seen,) = self.say({"what": "look"})
        assert isinstance(seen, dict)
        self.assertEqual(set(seen), {"chats", "agents", "map"})
        self.assertEqual([work["id"] for work in seen["map"]["works"]], ["t1"])
        self.assertEqual(self.say({"what": "look", "known": seen["map"]["mark"]}), [{"chats": False, "agents": [], "map": None}])
        for message in ({"what": "chat", "work": "t1"}, {"what": "search", "words": "login"}, {"what": "chat", "work": "t2"}):
            with self.subTest(message):  # whatever they send along, it is not up to them
                self.assertEqual(self.say({**message, "chats": True, "reading": True}), [{"error": "Abe does not share chats."}])
        self.abe.share_chats()
        (chat,) = self.say({"what": "chat", "work": "t1"})
        assert isinstance(chat, dict)
        self.assertEqual(chat["messages"][0]["outcome"], "Login session cookie fixed")
        self.assertEqual(self.say({"what": "chat", "work": "t2"}), [{"error": "There is no such chat here."}])

    def test_who_is_in_the_group_cannot_join_again(self) -> None:
        with self.abe.team() as team:
            team.invite.execute()
        hello = {"name": "Eve", "computer": "PC", "port": 1, "projects": [], "rule": "itself"}
        self.assertEqual(self.say({"what": "join", "hello": hello}), [{"error": "That is not something to ask here."}])
        self.assertEqual(len(self.abe.see().people), 1)

    def test_nonsense_gets_an_answer_and_does_no_harm(self) -> None:
        for message in (b"\n", b"[1]\n", b"{broken\n", b'"ask"\n', {}, {"what": 5}, {"what": "memory"}, {"what": "ask"}, {"what": "ask", "asked": []},
                        {"what": "ask", "asked": {"id": 1, "project": "app", "question": "x"}}, {"what": "greet", "hello": {"port": True}},
                        {"what": "greet", "hello": {"port": 99999999, "projects": []}}, {"what": "received", "letters": "all"},
                        {"what": "look", "known": 5}, {"what": "chat"}, {"what": "chat", "work": ["t1"]}, {"what": "search", "words": ""}):  # fmt: skip
            with self.subTest(message):
                (answer,) = self.say(message)
                assert isinstance(answer, dict)
                self.assertEqual(set(answer), {"error"})
        self.assertEqual(self.abe.questions(), [])
        self.assertEqual(self.sam.ask("Abe").state, "answered")

    def test_a_message_that_is_too_long_is_not_read(self) -> None:
        asked = {"id": "1", "project": "app", "question": "x" * 200_000}
        try:
            self.assertEqual([set(answer) for answer in self.say({"what": "ask", "asked": asked}) if isinstance(answer, dict)], [{"error"}])
        except OSError:
            pass  # or the line is simply closed
        self.assertEqual(self.abe.questions(), [])

    def test_an_answer_never_holds_more_than_an_answer(self) -> None:
        asked = {"id": "1", "project": "app", "question": "x"}
        waits, told = self.say({"what": "ask", "asked": asked})
        assert isinstance(told, dict)
        self.assertEqual(waits, {"wait": 180})
        self.assertEqual(set(told), {"state", "text", "looked"})

    def test_who_hangs_up_gets_the_answer_when_they_are_back(self) -> None:
        with self.sam.team() as team:
            member = team.ask._members.all()[0]
            question = Question(
                id=QuestionId("q1"), at=1.0, direction=Direction.OUT, member=member.id, person="Abe", project="app", text="How?", branch=""
            )
            question.fail("The line broke.")
            team.ask._log.keep(question)
        self.abe.agent.wait = True
        asked = {"what": "ask", "asked": {"id": "q1", "project": "app", "question": "How?"}}
        with call(HERE, self.abe.port, self.who, self.key, 5) as line:
            line.sendall(json.dumps(asked).encode() + b"\n")
            self.assertTrue(self.abe.agent.asked.wait(5))
        self.abe.agent.readings[-1].go_on.set()
        end = monotonic() + 5
        while self.sam.questions()[0].state != "answered" and monotonic() < end:
            self.sam.greet_everybody()
        self.assertEqual(self.sam.questions()[0].answer, "Use `login()`.")

    def test_a_greeting_tells_names_and_no_paths(self) -> None:
        hello = {"name": "Sam", "computer": "PC", "port": 1, "projects": ["site"], "rule": "itself"}
        said = json.dumps(self.say({"what": "greet", "hello": hello}))
        self.assertIn('"projects": ["app"]', said)
        self.assertNotIn("d:/", said)

    def test_only_this_network_is_let_in(self) -> None:
        for address, near in (("192.168.1.9", True), ("10.0.0.3", True), ("127.0.0.1", True), ("8.8.8.8", False), ("93.184.216.34", False)):
            with self.subTest(address):
                self.assertEqual(self.abe.door.verify_request(None, (address, 1)), near)

    def test_somebody_who_says_nothing_is_not_waited_for(self) -> None:
        with socket.create_connection((HERE, self.abe.port), 10) as silent:
            began = monotonic()
            self.assertEqual(self.sam.ask("Abe").state, "answered")  # the others are served meanwhile
            self.assertLess(monotonic() - began, 3)
            self.assertEqual(silent.recv(10), b"")  # and in the end the line is closed
            self.assertLess(monotonic() - began, 8)

    def test_what_goes_over_the_line_cannot_be_read(self) -> None:
        """Somebody in the middle hands everything on, and writes it down."""
        heard = bytearray()
        with socket.create_server((HERE, 0)) as middle:

            def listen() -> None:
                here, _ = middle.accept()
                with here, socket.create_connection((HERE, self.abe.port), 5) as there:
                    def carry(source: socket.socket, target: socket.socket) -> None:
                        try:
                            while part := source.recv(4096):
                                heard.extend(part)
                                target.sendall(part)
                            target.shutdown(socket.SHUT_WR)
                        except OSError:
                            pass
                    back = Thread(target=carry, args=(there, here))
                    back.start()
                    carry(here, there)
                    back.join()

            carrying = Thread(target=listen)
            carrying.start()
            with closing(connect(self.sam.folder / "memory.db")) as database, database:
                database.execute("UPDATE members SET port = ?", (middle.getsockname()[1],))
            self.assertEqual(self.sam.ask("Abe", question="the unmistakable question").answer, "Use `login()`.")
            carrying.join(5)
        self.assertGreater(len(heard), 200)
        for word in (b"unmistakable", b"login", b"question", self.key):
            self.assertNotIn(word, heard)
