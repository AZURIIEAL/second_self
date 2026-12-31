import json
import unittest
from contextlib import closing
from dataclasses import asdict
from unittest.mock import patch

from second_self.team.application.dto.chat_seen import ChatSeen
from second_self.team.application.dto.log_line import LogLine
from second_self.team.application.dto.map_seen import MapSeen
from second_self.team.application.dto.sight_seen import SightSeen
from second_self.team.application.errors import TeamError
from second_self.work.domain.models.ids import SessionId
from second_self.work.domain.models.running_agent import RunningAgent
from second_self.work.domain.models.turn import Turn
from second_self.work.infrastructure.sqlite.database import connect
from tests.team.computer import Computer, join, on_this_computer, start_group
from tests.work.samples import LOGIN, login, turn

SECRET = "the salary in my letter to the bank"
HOME = "d:/job-letters"


def agent(session: str, folder: str = "d:/app", doing: str = "Reading login.py", working: bool = True) -> RunningAgent:
    return RunningAgent(SessionId(session), folder, working, 5.0, doing, ("Looks for tests",))


class LookingTest(unittest.TestCase):
    """Abe has work in two open projects and in one he locks. Sam looks at it from another computer."""

    def setUp(self) -> None:
        on_this_computer(self)
        self.abe = Computer(self, self.work())
        self.sam = Computer(self)
        start_group(self.abe)
        join(self.abe, self.sam, "Sam")
        self.abe.lock(HOME)

    def work(self) -> list[Turn]:
        return [
            login(1),
            login(2),
            turn(3, SECRET, [f"{HOME}/letter.md"], session="s2", project=HOME, reply="It says 4000"),
            turn(4, "copy what the bank should know over", ["d:/app/notes.md", f"{HOME}/letter.md"], session="s3", reply="4000"),
            turn(5, "a page about me with a photo and links", ["d:/site/me.html", "d:/app/login.py"], session="s4", project="d:/site", reply="Made"),
            turn(6, "write down what we do about invoices", ["c:/temp/invoices.txt"], session="s5", reply="Done"),
        ]  # fmt: skip

    def look(self, known: str = "", reading: bool = False) -> SightSeen:
        with self.sam.team() as team:
            return team.look.look(self.sam.id_of("Abe"), known, reading)

    def map(self) -> MapSeen:
        found = self.look().map
        assert found
        return found

    def chat(self, work: str) -> ChatSeen:
        with self.sam.team() as team:
            return team.look.chat(self.sam.id_of("Abe"), work)

    def search(self, words: str) -> list[str]:
        with self.sam.team() as team:
            return list(team.look.search(self.sam.id_of("Abe"), words).works)

    def visits(self) -> list[LogLine]:
        return [line for line in self.abe.log() if line.kind == "looked"]

    def test_the_map_of_what_is_open(self) -> None:
        shown = self.map()
        self.assertEqual([(work.id, work.project, work.messages) for work in shown.works], [("t6", "app", 1), ("t5", "site", 1), ("t1", "app", 2)])
        self.assertEqual([(tie.one, tie.other, tie.files) for tie in shown.ties], [("t1", "t5", ("app/login.py",))])
        self.assertEqual([(file.path, file.works) for file in shown.files], [("app/login.py", ("t1", "t5"))])
        self.assertFalse(self.look().chats)

    def test_nothing_of_a_locked_project_gets_out(self) -> None:
        self.abe.share_chats()
        self.abe.running = [agent("s2", HOME, "Reading letter.md"), agent("s3"), agent("s1")]
        shown = self.look()
        assert shown.map
        everything = json.dumps([asdict(shown), *(asdict(self.chat(work.id)) for work in shown.map.works)])
        self.assertIn(LOGIN, everything)
        for hidden in ("job-letters", "letter.md", "salary", "bank", "4000", "t3", "t4", "d:/", "notes.md"):
            with self.subTest(hidden):
                self.assertNotIn(hidden, everything)
        self.assertEqual([work.quiet_for for work in shown.map.works], [0, 1, 2])  # or the gaps would tell how much is missing
        for work in ("t3", "t4", "nothing"):
            with self.subTest(work), self.assertRaisesRegex(TeamError, "^There is no such chat here.$"):
                self.chat(work)
        self.assertEqual((self.search("salary letter bank"), self.search("login cookie")[:1]), ([], ["t1"]))

    def test_what_is_left_out_of_a_chat_is_not_found_there(self) -> None:
        self.abe.share_chats()
        self.abe.remember([turn(7, "the invoices should look like in job-letters", session="s7", reply="They do")])
        self.assertEqual(self.chat("t7").messages[0].asked, "the invoices should look like in [left out]")
        self.assertEqual(self.search("job-letters"), [])
        self.assertIn("t7", self.search("invoices should look"))
        self.assertEqual([line.looked for line in self.visits()], [("the invoices should look like in [left out], in app",)])

    def test_a_lock_works_at_once(self) -> None:
        self.abe.share_chats()
        self.assertEqual(self.chat("t5").work.project, "site")
        self.abe.lock("d:/site")
        self.assertEqual({work.project for work in self.map().works}, {"app"})
        self.assertEqual((self.map().ties, self.map().files), ((), ()))
        with self.assertRaisesRegex(TeamError, "no such chat"):
            self.chat("t5")
        self.abe.lock("d:/site", False)
        self.assertEqual(self.chat("t5").work.project, "site")

    def test_a_locked_folder_inside_an_open_one(self) -> None:
        self.abe.remember([turn(7, "the private part", ["d:/app/private/x.py"], session="s7", project="d:/app/private")])
        self.abe.remember([turn(8, "change the private part from outside", ["d:/app/private/x.py"], session="s8")])
        self.assertIn("t7", [work.id for work in self.map().works])
        self.abe.lock("d:/app/private")
        self.assertNotIn("private", json.dumps(asdict(self.map())))

    def test_chats_stay_closed_until_they_are_shared(self) -> None:
        self.abe.running = [agent("s1")]
        for attempt in (lambda: self.chat("t1"), lambda: self.search("login")):
            with self.assertRaisesRegex(TeamError, "Abe does not share chats"):
                attempt()
        seen = self.look(reading=True)
        self.assertEqual([(a.project, a.work, a.asked, a.doing, a.helpers) for a in seen.agents], [("app", "t1", "", "", ())])
        self.assertEqual(self.abe.person("Sam").looking, "map")  # whatever they say, they read nothing
        self.abe.share_chats()
        chat = self.chat("t1")
        self.assertEqual([message.asked for message in chat.messages], [LOGIN, LOGIN])
        self.assertEqual(chat.messages[0].changed, ("app/login.py", "app/session.py"))
        self.assertEqual(self.chat("t6").messages[0].changed, ("elsewhere/invoices.txt",))
        self.assertEqual([(a.asked, a.doing) for a in self.look().agents], [(LOGIN, "Reading login.py")])
        self.abe.share_chats(False)
        with self.assertRaisesRegex(TeamError, "does not share"):
            self.chat("t1")
        self.assertEqual(self.abe.happened()[-2:], ["chats shared", "chats closed"])

    def test_nobody_is_written_to_but_the_developer(self) -> None:
        self.abe.share_chats()
        self.abe.running = [agent("s1", doing="Writing to you")]
        self.assertEqual([a.doing for a in self.look().agents], ["Writing an answer"])

    def test_the_map_is_only_sent_when_it_changed(self) -> None:
        mark = self.map().mark
        self.assertIsNone(self.look(mark).map)
        self.abe.remember([login(9)])
        again = self.look(mark).map
        assert again
        self.assertNotEqual(again.mark, mark)

    def test_an_answer_that_is_still_being_written_is_followed(self) -> None:
        def answers(reply: str) -> None:
            self.abe.remember([turn(6, "write down what we do about invoices", ["c:/temp/invoices.txt"], session="s5", reply=reply)])

        self.abe.share_chats()
        mark = self.map().mark
        answers("Made")  # as long as "Done", so only the words tell that it is another one
        self.assertIsNotNone(self.look(mark).map)
        self.abe.share_chats(False)
        mark = self.map().mark
        answers("Done, all of it")
        self.assertIsNone(self.look(mark).map, "who may not read chats is not told that one goes on")

    def test_who_looks_is_seen_and_written_down(self) -> None:
        self.abe.share_chats()
        self.assertEqual((self.visits(), self.abe.person("Sam").looking), ([], ""))
        self.look()
        self.assertEqual(self.abe.person("Sam").looking, "map")
        for work in ("t5", "t1", "t5"):
            self.chat(work)
        self.assertEqual(self.abe.person("Sam").looking, "chat")
        (visit,) = self.visits()
        self.assertEqual((visit.person, visit.state, len(visit.looked)), ("Sam", "working", 2))
        self.assertEqual(visit.looked[0], "a page about me with a photo and links, in site")
        with patch("second_self.bootstrap.time.time", return_value=visit.at + 60):
            self.assertEqual((self.visits()[0].state, self.abe.person("Sam").looking), ("", ""))
        with patch("second_self.bootstrap.time.time", return_value=visit.at + 7000):
            self.look()
            self.assertEqual([line.looked for line in self.visits()], [(), visit.looked])
        self.assertEqual(self.sam.log()[0].kind, "joined")  # looking leaves nothing at the one who looks

    def test_nobody_looks_without_leave(self) -> None:
        with self.abe.team() as team:
            team.rules.execute("off")
            with self.assertRaisesRegex(TeamError, "nobody can look"):
                team.preview.look()
        with self.assertRaisesRegex(TeamError, "Abe shows nobody their work"):
            self.look()
        with self.abe.team() as team:
            team.rules.execute("ask")
        self.assertTrue(self.map().works)
        with closing(connect(self.abe.folder / "memory.db")) as database, database:
            database.execute("UPDATE members SET let_in = 0")
        with self.assertRaisesRegex(TeamError, "has not said yes to you"):
            self.look()
        self.assertEqual(len(self.visits()), 1)
        with self.abe.team() as team, self.assertRaisesRegex(TeamError, "not in this group"):
            team.show.look("f" * 32)
        with self.sam.team() as team, self.assertRaisesRegex(TeamError, "not in your group"):
            team.look.look("nobody")

    def test_somebody_who_is_away_shows_nothing(self) -> None:
        self.abe.door.shutdown()
        self.abe.door.server_close()
        with self.assertRaisesRegex(TeamError, "Nobody is there"):
            self.look()

    def test_the_developer_sees_what_they_see(self) -> None:
        with self.abe.team() as team:
            mine = team.preview.look()
            self.assertEqual(mine, team.show.look(self.abe.id_of("Sam")))
            for attempt in (lambda: team.preview.chat("t1"), lambda: team.preview.search("login")):
                with self.assertRaisesRegex(TeamError, "You do not share"):
                    attempt()
            team.share_chats.execute(True)
            self.assertEqual(team.preview.chat("t1"), self.chat("t1"))
            self.assertEqual(team.preview.search("login cookie").works[:1], ("t1",))
            with self.assertRaisesRegex(TeamError, "no such chat"):
                team.preview.chat("t3")
        alone = Computer(self, [login(1)])
        with alone.team() as team:
            with self.assertRaisesRegex(TeamError, "nobody sees anything"):
                team.preview.look()
            with self.assertRaisesRegex(TeamError, "not in a group"):
                team.share_chats.execute(True)

    def test_somebody_without_any_work(self) -> None:
        with self.abe.team() as team:
            seen = team.look.look(self.abe.id_of("Sam"))
        assert seen.map
        self.assertEqual((seen.map.works, seen.agents), ((), ()))
