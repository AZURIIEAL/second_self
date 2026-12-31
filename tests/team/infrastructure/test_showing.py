import json
import unittest
from unittest.mock import patch

from second_self.team.domain.errors import Unreachable
from second_self.team.infrastructure.network.showing import NetworkShowing
from second_self.team.infrastructure.network.sight_decoding import chat_in, matches_in, sight_in
from second_self.team.infrastructure.raw import Raw
from tests.team.infrastructure.test_colleagues import at

WORK: Raw = {"id": "t1", "name": "Login", "project": "app", "layer": "active", "messages": 2, "last_at": 5.5, "quiet_for": 0, "unfinished": True}


class ShowingTest(unittest.TestCase):
    """What another computer shows can be anything. The page has to stay whole."""

    def test_what_makes_sense_comes_through(self) -> None:
        shown = {"mark": "m", "works": [WORK, {**WORK, "id": "t2"}], "ties": [{"one": "t1", "other": "t2", "strength": 0.5, "files": ["app/a.py"]}], "files": [{"path": "app/a.py", "works": ["t1", "t2"]}]}
        agent = {"project": "app", "working": True, "since": 3, "work": "t1", "work_name": "Login", "asked": "Do\nit", "doing": "Reading", "helpers": ["One"]}
        sight = sight_in({"chats": True, "agents": [agent], "map": shown})
        assert sight.map
        self.assertEqual((sight.chats, sight.map.mark, [work.id for work in sight.map.works]), (True, "m", ["t1", "t2"]))
        self.assertEqual((sight.map.ties[0].strength, sight.map.files[0].works), (0.5, ("t1", "t2")))
        self.assertEqual((sight.agents[0].asked, sight.agents[0].since, sight.agents[0].helpers), ("Do\nit", 3.0, ("One",)))
        chat = chat_in({"work": WORK, "messages": [{"id": "1", "at": 1, "asked": "a", "outcome": "b", "changed": ["app/a.py"], "decisions": [{"question": "q", "picked": "p", "turned_down": ["x"]}]}]})
        self.assertEqual((chat.work.name, chat.messages[0].asked, chat.messages[0].decisions[0].turned_down), ("Login", "a", ("x",)))
        self.assertEqual(matches_in({"works": ["t1", 5, "t2"]}), ("t1", "t2"))

    def test_what_makes_none_does_no_harm(self) -> None:
        self.assertIsNone(sight_in({}).map)
        self.assertEqual((sight_in({"chats": "yes", "agents": 5}).chats, chat_in({}).messages, matches_in({"works": "x"})), (False, (), ()))
        wild = [{"id": "t1", "name": "x\x00\n" * 900, "layer": "<b>", "messages": -5, "last_at": 10**400}, {"id": "", "name": "no id"}, {"id": "a/../b"}, {"id": "x" * 101}, 7, None]
        for wrong in (float("nan"), float("inf"), "5", True, -1, 1e300):
            tie = {"one": "t1", "other": "t1", "strength": wrong, "files": ["a"]}
            sight = sight_in({"map": {"mark": [], "works": wild, "ties": [tie, {"one": "t1", "other": "gone", "files": ["a"]}], "files": [{"path": "a", "works": ["gone", "t1"]}]}})
            assert sight.map
            (work,), (kept,), (file,) = sight.map.works, sight.map.ties, sight.map.files
            self.assertEqual((work.layer, work.messages, work.last_at, kept.strength, file.works), ("archive", 0, 0.0, 0.0, ("t1",)))
            self.assertLessEqual(len(work.name), 300)
            self.assertNotIn("\n", work.name)
            json.dumps((work.last_at, kept.strength), allow_nan=False)

    def test_an_older_second_self_is_told_apart(self) -> None:
        with patch("second_self.team.infrastructure.network.showing.reach", side_effect=Unreachable("That is not something to ask here.")):
            with self.assertRaisesRegex(Unreachable, "The Second Self of Abe is too old"):
                NetworkShowing().look(at("127.0.0.1", 1), "", False)
        with patch("second_self.team.infrastructure.network.showing.reach", side_effect=Unreachable("No answer came.")):
            with self.assertRaisesRegex(Unreachable, "^No answer came.$"):
                NetworkShowing().search(at("127.0.0.1", 1), "x")
