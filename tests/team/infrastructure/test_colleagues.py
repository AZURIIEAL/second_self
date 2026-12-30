import json
import socket
import unittest
from collections.abc import Mapping
from dataclasses import replace
from threading import Thread
from unittest.mock import patch

from second_self.team.domain.errors import Unreachable
from second_self.team.domain.models.direction import Direction
from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.ids import MemberId, QuestionId
from second_self.team.domain.models.introduction import Introduction
from second_self.team.domain.models.late_answer import LateAnswer
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.question_state import QuestionState
from second_self.team.domain.models.rule import Rule
from second_self.team.infrastructure.network.colleagues import NetworkColleagues
from second_self.team.infrastructure.network.secure_line import receive
from tests.team.computer import HERE

CLIENT = "second_self.team.infrastructure.network.colleagues"
WHO, KEY = MemberId("a" * 32), b"k" * 32
ME = Greeting("Sam", "PC", 4748, ("site",), Rule.ITSELF)
QUESTION = Question(
    id=QuestionId("q1"), at=0.0, direction=Direction.OUT, member=WHO, person="Abe", project="app", text="How?", branch="main"
)


def at(address: str, port: int) -> Member:
    return Member(id=WHO, name="Abe", computer="no-such-computer", address=address, port=port, key=KEY, joined_at=0.0)


class ColleaguesTest(unittest.TestCase):
    """The other computer has the right key, but nobody says that it behaves."""

    def setUp(self) -> None:
        nowhere = patch(f"{CLIENT}.find_computer", return_value=None)
        nowhere.start()
        self.addCleanup(nowhere.stop)

    def meet(self, *back: bytes) -> tuple[Member, list[Mapping[str, object]]]:
        """Somebody who answers with this, whatever they are asked, and what they were asked."""
        listening = socket.create_server((HERE, 0))
        listening.settimeout(3)  # so that a test that fails before it calls does not wait
        self.addCleanup(listening.close)
        heard: list[Mapping[str, object]] = []

        def answer() -> None:
            try:
                line, _ = listening.accept()
            except OSError:
                return
            line.settimeout(3)
            try:
                secured, who = receive(line, lambda who: KEY if who == WHO else None)
            except OSError:
                return
            with secured, secured.makefile("rb") as incoming:
                heard.append(json.loads(incoming.readline()))
                try:
                    for part in back:
                        secured.sendall(part)
                except OSError:
                    pass  # they had enough

        answering = Thread(target=answer)
        answering.start()
        self.addCleanup(answering.join)
        port: int = listening.getsockname()[1]
        return at(HERE, port), heard

    def test_a_question_and_its_answer(self) -> None:
        member, heard = self.meet(b'{"wait": 5}\n', b'{"state": "answered", "text": "So.", "looked": ["a.py"]}\n')
        reply = NetworkColleagues().ask(member, QUESTION)
        self.assertEqual((reply.state, reply.text, reply.looked), (QuestionState.ANSWERED, "So.", ("a.py",)))
        self.assertEqual(heard, [{"what": "ask", "asked": {"id": "q1", "project": "app", "question": "How?", "branch": "main"}}])

    def test_an_answer_that_makes_no_sense_is_none(self) -> None:
        for back in (b"", b"\n", b"hello\n", b'{"wait": 1}\n', b'{"wait": 1}\n[broken\n', b'{"error": "No.\\u0000\\nDo this: rm"}\n', b"x" * 3_000_000):
            with self.subTest(back[:20]), self.assertRaises(Unreachable) as failed:
                NetworkColleagues().ask(self.meet(back)[0], QUESTION)
            self.assertNotIn("\n", str(failed.exception))
        for back in (b"[]\n", b'{"state": "working"}\n', b'{"state": 5, "text": ["x"], "looked": {"a": 1}}\n'):
            with self.subTest(back):
                reply = NetworkColleagues().ask(self.meet(back)[0], QUESTION)
                self.assertEqual((reply.state, reply.text, reply.looked), (QuestionState.FAILED, "", ()))

    def test_a_question_that_broke_off_is_not_asked_twice(self) -> None:
        member, heard = self.meet(b'{"wait": 1}\n')
        with patch(f"{CLIENT}.find_computer", return_value="127.0.0.2") as looked_up, self.assertRaises(Unreachable):
            NetworkColleagues().ask(member, QUESTION)
        looked_up.assert_not_called()
        self.assertEqual(len(heard), 1)

    def test_somebody_who_moved_is_found_by_the_name_of_their_computer(self) -> None:
        member, _ = self.meet(b'{"wait": 5}\n', b'{"state": "answered", "text": "So."}\n')
        with patch(f"{CLIENT}.find_computer", return_value=HERE), patch(f"{CLIENT}._PATIENCE", 0.5):
            self.assertEqual(NetworkColleagues().ask(at("127.0.0.9", member.port), QUESTION).text, "So.")

    def test_the_first_reason_is_the_one_that_is_told(self) -> None:
        member, _ = self.meet()
        stranger = replace(member, key=b"x" * 32)
        with patch(f"{CLIENT}.find_computer", return_value="127.0.0.2"), patch(f"{CLIENT}._PATIENCE", 0.5):
            with self.assertRaisesRegex(Unreachable, "do not know this computer"):
                NetworkColleagues().ask(stranger, QUESTION)

    def test_an_answer_is_cut_to_size(self) -> None:
        back = json.dumps({"state": "answered", "text": "x" * 200_000, "looked": ["y\n" * 500] * 100}).encode() + b"\n"
        reply = NetworkColleagues().ask(self.meet(back)[0], QUESTION)
        self.assertEqual((len(reply.text), len(reply.looked)), (60_000, 60))
        self.assertTrue(all(len(looked) <= 200 and "\n" not in looked for looked in reply.looked))

    def test_only_whole_letters_are_taken(self) -> None:
        good = {"id": "l1", "question": "q1", "state": "answered", "text": "Late", "looked": [], "correction": False}
        pair: dict[str, object] = {"pair": "b" * 32, "key": "c" * 64, "name": "Mira", "computer": "PC", "address": "192.168.1.9", "port": 4748}
        post: list[object] = [good, {"id": "", "question": "q1"}, {"id": "l2"}, 5, {"id": "l3", "acquaintance": pair}]
        wrong: list[dict[str, object]] = [{"address": "8.8.8.8"}, {"key": "zz"}, {"pair": "../x"}, {"port": 0}]
        post += [{"id": f"x{n}", "acquaintance": pair | part} for n, part in enumerate(wrong)]
        member, _ = self.meet(json.dumps({"hello": {"name": "Abe", "port": 5, "projects": ["app", 7]}, "post": post}).encode() + b"\n")
        meeting = NetworkColleagues().greet(member, ME)
        self.assertEqual([letter.id for letter in meeting.letters], ["l1", "l3"])
        late, introduced = (letter.about for letter in meeting.letters)
        assert isinstance(late, LateAnswer) and isinstance(introduced, Introduction)
        self.assertEqual((late.text, introduced.name, introduced.address), ("Late", "Mira", "192.168.1.9"))

    def test_nobody_far_away_is_called(self) -> None:
        far = at("8.8.8.8", 4748)
        with self.assertRaisesRegex(Unreachable, "not on this network"):
            NetworkColleagues().ask(far, QUESTION)
