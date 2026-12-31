import json
import tempfile
import unittest
from collections.abc import Mapping
from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread

from second_self.bootstrap import following, knowing, remembering, talking
from second_self.interfaces.network.door import Door
from second_self.interfaces.network.doorkeeper import Doorkeeper
from second_self.interfaces.web.api import Api
from second_self.interfaces.web.chat_api import ChatApi
from second_self.interfaces.web.server import WebServer
from second_self.interfaces.web.team_api import TeamApi
from second_self.team.infrastructure.network.secure_line import receive
from second_self.work.infrastructure.sqlite.database import connect
from tests.conversation.fakes import FakeAssistant
from tests.team.computer import HERE, Computer, join, on_this_computer, start_group
from tests.work.samples import LOGIN, login, turn

KEY = "the-key"


class TeamApiTest(unittest.TestCase):
    """Everything the page does with others, asked the way the page asks it."""

    def setUp(self) -> None:
        on_this_computer(self)
        self.abe = Computer(self, [login(1), turn(2, "my letter", project="d:/cv", reply="Written")])
        self.sam = Computer(self, [turn(1, "a profile page", project="d:/site", reply="Made")])
        self.page = self.page_of(self.abe)

    def page_of(self, computer: Computer) -> int:
        """The door of a test computer is open already, so this keeper only has to be nudged and never begins."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        database = connect(computer.folder / "memory.db", any_thread=True)
        self.addCleanup(database.close)
        work = following(database, Path(folder.name))
        keeper = Doorkeeper(computer.team, lambda port: Door(HERE, port, receive, computer.team))
        chats = ChatApi(talking(work, Path(folder.name), FakeAssistant()))
        server = WebServer(Api(work, remembering(work), knowing(database, work)), chats, TeamApi(computer.team, keeper), 0, KEY)
        self.addCleanup(server.server_close)
        serving = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        serving.start()
        self.addCleanup(serving.join)
        self.addCleanup(server.shutdown)
        return server.server_port

    def visit(self, page: int, method: str, path: str, body: str | None = None, key: str = KEY) -> tuple[int, object]:
        host = f"127.0.0.1:{page}"
        headers = {"Host": host, "X-Second-Self-Key": key, "Origin": f"http://{host}", "Content-Type": "application/json"}
        with closing(HTTPConnection("127.0.0.1", page, timeout=10)) as connection:
            connection.request(method, path, body, headers)
            answer = connection.getresponse()
            said: object = json.loads(answer.read() or b"null")
            return answer.status, said

    def see(self, path: str = "team", page: int = 0) -> Mapping[str, object]:
        status, said = self.visit(page or self.page, "GET", f"/api/{path}")
        assert status == 200 and isinstance(said, dict), said
        return said

    def change(self, what: str, **given: str | bool) -> tuple[int, object]:
        return self.visit(self.page, "POST", f"/api/{what}", json.dumps(given))

    def locked(self) -> list[object]:
        projects = self.see()["projects"]
        assert isinstance(projects, list)
        self.assertEqual({project["name"] for project in projects}, {"app", "cv"})
        return [project["path"] for project in projects if project["locked"]]

    def first(self, of: Mapping[str, object], name: str) -> Mapping[str, object]:
        many = of[name]
        assert isinstance(many, list) and many and isinstance(many[0], dict)
        return many[0]

    def test_a_whole_life_of_a_group(self) -> None:
        before = self.see()
        self.assertEqual((before["group"], before["people"], before["problem"], self.locked()), (None, [], "", []))
        self.assertEqual(self.change("team/start", name="Studio Two", me="Abe")[0], 200)
        self.assertEqual(self.change("team/invite")[0], 200)
        invitation = self.see()["invitation"]
        assert isinstance(invitation, dict)
        there = self.page_of(self.sam)
        joining = json.dumps({"code": str(invitation["code"]).lower(), "me": "Sam"})
        self.assertEqual(self.visit(there, "POST", "/api/team/join", joining)[0], 200)
        self.assertEqual(self.first(self.see(), "people")["projects"], [])  # nothing is told before the first greeting
        self.sam.greet_everybody()
        person = self.first(self.see(), "people")
        self.assertEqual((person["name"], person["let_in"], person["projects"], person["asked"]), ("Sam", True, ["site"], 0))
        self.assertIsNone(self.see()["invitation"])
        self.assertEqual(self.change("team/limits", a_day="12", longest="90")[0], 200)
        self.assertEqual(self.change("team/rule", rule="ask")[0], 200)
        group = self.see()["group"]
        assert isinstance(group, dict)
        self.assertEqual((group["a_day"], group["longest"], group["rule"]), (12, 90, "ask"))

        self.sam.ask("Abe")
        self.assertEqual(self.see()["waiting"], 1)
        line = self.first(self.see("log?part=needs"), "lines")
        self.assertEqual((line["kind"], line["state"], line["answer"], line["person"]), ("question", "prepared", "Use `login()`.", "Sam"))
        self.assertEqual(self.change("team/send", id=str(line["id"]), text="Use `enter()`.")[0], 200)
        self.assertEqual(self.change("team/correct", id=str(line["id"]), text="No, `login()`.")[0], 200)
        self.assertEqual(self.first(self.see("log?words=enter"), "lines")["correction"], "No, `login()`.")

        self.assertEqual(self.change("team/remove", id=str(person["id"]))[0], 200)
        self.assertEqual(self.see()["people"], [])
        self.assertEqual(self.change("team/leave")[0], 200)
        self.assertIsNone(self.see()["group"])

    def test_looking_at_each_other(self) -> None:
        self.assertEqual(self.visit(self.page, "GET", "/api/team/look?person=me")[0], 400)  # not in a group
        start_group(self.abe)
        join(self.abe, self.sam, "Sam")
        there, abe = self.page_of(self.sam), self.sam.id_of("Abe")
        self.assertEqual(self.change("lock", project="d:/cv", locked=True)[0], 200)
        seen = self.see(f"team/look?person={abe}", there)
        shown = seen["map"]
        assert isinstance(shown, dict)
        self.assertEqual([work["project"] for work in shown["works"]], ["app"])
        self.assertEqual(self.first(self.see(), "people")["looking"], "map")
        self.assertEqual(self.see("team/look?person=me"), seen)
        self.assertIsNone(self.see(f"team/look?person=me&known={shown['mark']}")["map"])
        for path in (f"team/chat?person={abe}&work=t1", f"team/search?person={abe}&words=login"):
            self.assertEqual(self.visit(there, "GET", f"/api/{path}"), (400, {"error": "Abe does not share chats."}))
        self.assertEqual(self.change("team/chats", shared=True)[0], 200)
        group = self.see()["group"]
        assert isinstance(group, dict)
        self.assertTrue(group["shares_chats"])
        self.assertEqual(self.first(self.see(f"team/chat?person={abe}&work=t1", there), "messages")["outcome"], "Login session cookie fixed")
        self.assertEqual(self.see(f"team/search?person={abe}&words=login", there), {"works": ["t1"]})
        self.assertEqual(self.see("team/chat?person=me&work=t1")["work"], self.see(f"team/chat?person={abe}&work=t1", there)["work"])
        self.see(f"team/look?person={abe}&reading=yes", there)
        self.assertEqual(self.first(self.see(), "people")["looking"], "chat")
        looked = self.first(self.see("log?words=twice"), "lines")
        self.assertEqual((looked["kind"], looked["looked"], looked["state"]), ("looked", [f"{LOGIN}, in app"], "working"))

    def test_a_lock_is_given_and_taken_and_written_down(self) -> None:
        self.assertEqual(self.change("lock", project="d:/cv", locked=True)[0], 200)
        self.assertEqual(self.locked(), ["d:/cv"])
        self.assertEqual(self.first(self.see("log"), "lines")["kind"], "locked")
        self.assertEqual(self.change("lock", project="d:/cv", locked=False)[0], 200)
        self.assertEqual(self.locked(), [])

    def test_mistakes_are_explained(self) -> None:
        wrong: list[tuple[str, dict[str, str | bool]]] = [
            ("lock", {"project": "d:/gone", "locked": True}),
            ("lock", {"project": "d:/cv", "locked": "yes"}),
            ("lock", {"project": "d:/cv"}),
            ("team/start", {"name": "", "me": "Abe"}),
            ("team/join", {"code": "hello", "me": "Sam"}),
            ("team/invite", {}),
            ("team/limits", {"a_day": "many", "longest": "90"}),
            ("team/limits", {"a_day": "-1", "longest": "90"}),
            ("team/stop", {"id": "gone"}),
            ("team/send", {"id": "gone", "text": "x"}),
            ("team/remove", {"id": "gone"}),
            ("team/rule", {"rule": "all"}),
            ("team/chats", {"shared": "yes"}),
            ("team/chats", {"shared": True}),
        ]
        for what, given in wrong:
            with self.subTest(what, **given):
                status, said = self.change(what, **given)
                self.assertEqual(status, 400)
                assert isinstance(said, dict)
                self.assertTrue(str(said["error"]).endswith("."), said)
        for path in ("log?part=everything", "log?before=yesterday"):
            with self.subTest(path):
                self.assertEqual(self.visit(self.page, "GET", f"/api/{path}")[0], 400)

    def test_none_of_it_works_without_the_key(self) -> None:
        self.assertEqual(self.visit(self.page, "GET", "/api/team", key="wrong")[0], 401)
        self.assertEqual(self.visit(self.page, "POST", "/api/lock", '{"project": "d:/cv", "locked": true}', key="")[0], 401)
        self.assertEqual(self.locked(), [])

    def test_the_log_comes_in_pages(self) -> None:
        for n in range(30):
            self.abe.lock("d:/cv", locked=n % 2 == 0)
        page = self.see("log")
        lines, more = page["lines"], page["more"]
        assert isinstance(lines, list)
        self.assertTrue(more or len(lines) == 30)
