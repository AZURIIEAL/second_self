import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import AbstractContextManager, closing
from dataclasses import replace
from http.client import HTTPConnection
from pathlib import Path
from socket import create_connection
from threading import Thread

from second_self.bootstrap import following, knowing, remembering, talking
from second_self.conversation.domain.models.ids import RequestId, SessionId
from second_self.conversation.domain.models.question import Question
from second_self.conversation.domain.models.request import Request
from second_self.interfaces.network.door import Door
from second_self.interfaces.network.doorkeeper import Doorkeeper
from second_self.interfaces.web.api import Api
from second_self.interfaces.web.chat_api import ChatApi
from second_self.interfaces.web.server import WebServer
from second_self.interfaces.web.team_api import TeamApi
from second_self.team.application.team_actions import TeamActions
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository
from tests.conversation.fakes import FakeAssistant
from tests.work.samples import login, pay

KEY = "the-key"


def no_team() -> AbstractContextManager[TeamActions]:
    raise AssertionError("Nothing here is about the team.")


def no_door(port: int) -> Door:
    raise AssertionError("Nothing here opens a door.")


class WebServerTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        database = connect(Path(folder.name, "memory.db"), any_thread=True)
        self.addCleanup(database.close)
        self.database = database
        SqliteTurnRepository(database).save([login(1), pay(2), pay(3)])
        work = following(database, Path(folder.name))
        self.claude = FakeAssistant()
        self.api = Api(work, remembering(work), knowing(database, work))
        self.chats = ChatApi(talking(work, Path(folder.name), self.claude))
        self.team = TeamApi(no_team, Doorkeeper(no_team, no_door))
        self.server = WebServer(self.api, self.chats, self.team, 0, KEY)
        self.folder = folder.name
        self.addCleanup(self.server.server_close)
        serving = Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01})
        serving.start()
        self.addCleanup(serving.join)
        self.addCleanup(self.server.shutdown)
        self.host = f"127.0.0.1:{self.server.server_port}"

    def visit(self, method: str, path: str, body: str | None = None, **headers: str) -> tuple[int, str]:
        named = {name.replace("_", "-"): value for name, value in headers.items()}
        with closing(HTTPConnection("127.0.0.1", self.server.server_port, timeout=10)) as connection:
            connection.request(method, path, body, {"Host": self.host, "X-Second-Self-Key": KEY} | named)
            answer = connection.getresponse()
            return answer.status, answer.read().decode()

    def change(self, what: str, **given: str | bool | dict[str, str]) -> tuple[int, str]:
        return self.visit("POST", f"/api/{what}", json.dumps(given), Origin=f"http://{self.host}", Content_Type="application/json")

    def test_the_page_and_its_parts(self) -> None:
        for path, sign in (("/", "<!doctype html>"), ("/app.js", "import"), ("/style.css", ":root"), ("/logo.svg", "<svg")):
            with self.subTest(path):
                status, body = self.visit("GET", path)
                self.assertEqual(status, 200)
                self.assertIn(sign, body)

    def test_the_letters_are_sent_as_a_font(self) -> None:
        with closing(HTTPConnection("127.0.0.1", self.server.server_port, timeout=10)) as connection:
            connection.request("GET", "/figtree.woff2", headers={"Host": self.host})
            answer = connection.getresponse()
            self.assertEqual((answer.status, answer.getheader("Content-Type")), (200, "font/woff2"))
            self.assertEqual(answer.read()[:4], b"wOF2")

    def test_nothing_else_on_the_disk_is_served(self) -> None:
        for path in ("/../server.py", "/..%2fserver.py", "/types.d.ts", "/jsconfig.json", "/nothing", "/api/nothing"):
            with self.subTest(path):
                self.assertEqual(self.visit("GET", path)[0], 404)

    def test_work_can_be_seen_and_changed(self) -> None:
        threads: list[dict[str, object]] = json.loads(self.visit("GET", "/api/work")[1])["threads"]
        self.assertEqual([(t["id"], t["messages"], t["quiet_for"]) for t in threads], [("t2", 2, 0), ("t1", 1, 2)])
        self.assertEqual(json.loads(self.visit("GET", "/api/ties")[1]), {"ties": [], "files": []})
        self.assertEqual(self.change("rename", id="t1", name="The login")[0], 200)
        self.assertEqual(self.change("pin", id="t1", pinned=True)[0], 200)
        seen = json.loads(self.visit("GET", "/api/thread?id=t1")[1])
        self.assertEqual((seen["thread"]["name"], seen["thread"]["pinned"]), ("The login", True))
        self.assertEqual(seen["exchanges"][0]["outcome"], "Login session cookie fixed")
        found = json.loads(self.visit("GET", "/api/search?question=stripe%20checkout")[1])
        self.assertEqual(found[0]["work"]["id"], "t2")

    def test_open_ends_can_be_seen_and_settled(self) -> None:
        asked = replace(login(1, session="s0"), outcome="Fixed. Shall I add a logout button?")
        SqliteTurnRepository(self.database).save([asked])
        found = json.loads(self.visit("GET", "/api/open")[1])
        self.assertEqual([end["questions"] for end in found["ends"]], [["Shall I add a logout button?"]])
        self.assertEqual(self.change("settle", id="t1", settled=True)[0], 200)
        self.assertEqual(json.loads(self.visit("GET", "/api/open")[1]), {"ends": [], "own_commits": []})
        self.assertEqual(self.change("settle", id="t1", settled="yes")[0], 400)

    def test_a_browser_may_ask_for_everything_at_once(self) -> None:
        busy = WebServer(self.api, self.chats, self.team, 0, KEY)  # it listens, but has not begun to answer
        self.addCleanup(busy.server_close)
        for _ in range(40):
            self.addCleanup(create_connection(("127.0.0.1", busy.server_port), timeout=0.5).close)

    def test_mistakes_are_explained(self) -> None:
        for status, body in (self.visit("GET", "/api/thread"), self.visit("GET", "/api/thread?id=zz"), self.change("pin", id="t1"), self.change("agree", id="zz")):
            with self.subTest(body):
                self.assertEqual(status, 400)
                self.assertTrue(json.loads(body)["error"])

    def test_a_chat_can_be_held(self) -> None:
        status, body = self.change("chat/start", folder=self.folder, mode="auto", text="Hello")
        self.assertEqual(status, 200, body)
        id, line = json.loads(body)["id"], self.claude.lines[0]
        line.claude.began(SessionId("s9"))
        line.claude.asked(Request(RequestId("r1"), "?", questions=(Question("Tea?", (), several=False),)))
        self.assertEqual([chat["state"] for chat in json.loads(self.visit("GET", "/api/chats")[1])], ["waiting"])
        self.assertEqual(self.change("chat/allow", id=id, request="r1", remember=False, answers={"Tea?": "Green"})[0], 200)
        line.claude.answered("Green it is")
        news = json.loads(self.visit("GET", f"/api/chat?id={id}&since=0")[1])
        self.assertEqual([entry["kind"] for entry in news["entries"]], ["said", "request", "answer"])
        self.assertEqual(news["entries"][1]["questions"][0]["picked"], "Green")
        for what, given in {"say": {"text": "More"}, "mode": {"mode": "ask"}, "stop": {}, "close": {}}.items():
            with self.subTest(what):
                self.assertEqual(self.change(f"chat/{what}", id=id, **given)[0], 200)
        self.assertTrue(line.closed)
        self.assertEqual(self.change("chat/say", id=id, text="More")[0], 400)

    def test_following_a_chat_keeps_nobody_waiting(self) -> None:
        id = json.loads(self.change("chat/start", folder=self.folder, mode="auto", text="Hello")[1])["id"]
        seen = json.loads(self.visit("GET", f"/api/chat?id={id}&since=0")[1])["version"]
        with ThreadPoolExecutor(1) as pool:
            waiting = pool.submit(self.visit, "GET", f"/api/chat?id={id}&since={seen}")
            self.assertEqual(self.visit("GET", "/api/work")[0], 200)  # the memory answers meanwhile
            self.assertFalse(waiting.done())
            self.claude.lines[0].claude.answered("Hi")
            self.assertIn("Hi", waiting.result(timeout=5)[1])

    def test_earlier_conversations_are_listed(self) -> None:
        SqliteTurnRepository(self.database).save([replace(pay(9, session="s2"), title="Payments")])
        found = json.loads(self.visit("GET", "/api/sessions")[1])
        self.assertEqual([(s["id"], s["messages"]) for s in found], [("s2", 1), ("s1", 3)])
        self.assertEqual(found[0]["name"], "Payments")
        self.assertTrue(found[1]["name"].startswith("fix the login form"))
        self.assertEqual(self.change("chat/continue", session="s2", mode="auto")[0], 400)  # its file is not there

    def test_nothing_happens_without_the_key(self) -> None:
        for shown in ("", "the-ke", "another"):
            with self.subTest(shown):
                self.assertEqual(self.visit("GET", "/api/work", X_Second_Self_Key=shown)[0], 401)
                started = self.visit(
                    "POST", "/api/chat/start", json.dumps({"folder": self.folder, "mode": "auto", "text": "Hello"}),
                    Origin=f"http://{self.host}", Content_Type="application/json", X_Second_Self_Key=shown,
                )  # fmt: skip
                self.assertEqual(started[0], 401)
        self.assertEqual(self.claude.opened, [])
        self.assertEqual(self.server.url, f"http://{self.host}/#key={KEY}")

    def test_other_websites_are_kept_out(self) -> None:
        port = self.server.server_port
        page, plain = f"http://{self.host}", "application/json"
        body = json.dumps({"id": "t1"})
        for name, visit in {
            "a name that was made to point here": self.visit("GET", "/api/work", Host=f"evil.example:{port}"),
            "a request from another site": self.visit("GET", "/api/work", Sec_Fetch_Site="cross-site"),
            "a change from another site": self.visit("POST", "/api/finish", body, Origin="http://evil.example", Content_Type=plain),
            "a change from another local page": self.visit("POST", "/api/finish", body, Origin="http://127.0.0.1:1", Content_Type=plain),
            "a change that does not say where it is from": self.visit("POST", "/api/finish", body, Content_Type=plain),
            "a form": self.visit("POST", "/api/finish", body, Origin=page, Content_Type="text/plain"),
        }.items():
            with self.subTest(name):
                self.assertEqual(visit[0], 403)
        self.assertEqual(self.server.server_address[0], "127.0.0.1")


if __name__ == "__main__":
    unittest.main()
