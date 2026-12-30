import json
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from http.client import HTTPConnection
from pathlib import Path
from socket import create_connection
from threading import Thread

from second_self.bootstrap import following, knowing, remembering
from second_self.interfaces.web.api import Api
from second_self.interfaces.web.server import WebServer
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository
from tests.work.samples import login, pay


class WebServerTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        database = connect(Path(folder.name, "memory.db"), any_thread=True)
        self.addCleanup(database.close)
        self.database = database
        SqliteTurnRepository(database).save([login(1), pay(2), pay(3)])
        work = following(database, Path(folder.name))
        self.server = WebServer(Api(work, remembering(work), knowing(database, work)), port=0)
        self.addCleanup(self.server.server_close)
        serving = Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01})
        serving.start()
        self.addCleanup(serving.join)
        self.addCleanup(self.server.shutdown)
        self.host = f"127.0.0.1:{self.server.server_port}"

    def visit(self, method: str, path: str, body: str | None = None, **headers: str) -> tuple[int, str]:
        named = {name.replace("_", "-"): value for name, value in headers.items()}
        with closing(HTTPConnection("127.0.0.1", self.server.server_port, timeout=10)) as connection:
            connection.request(method, path, body, {"Host": self.host} | named)
            answer = connection.getresponse()
            return answer.status, answer.read().decode()

    def change(self, what: str, **given: str | bool) -> tuple[int, str]:
        return self.visit("POST", f"/api/{what}", json.dumps(given), Origin=f"http://{self.host}", Content_Type="application/json")

    def test_the_page_and_its_parts(self) -> None:
        for path, sign in (("/", "<!doctype html>"), ("/app.js", "import"), ("/style.css", ":root"), ("/logo.svg", "<svg")):
            with self.subTest(path):
                status, body = self.visit("GET", path)
                self.assertEqual(status, 200)
                self.assertIn(sign, body)

    def test_nothing_else_on_the_disk_is_served(self) -> None:
        for path in ("/../server.py", "/..%2fserver.py", "/types.d.ts", "/jsconfig.json", "/nothing", "/api/nothing"):
            with self.subTest(path):
                self.assertEqual(self.visit("GET", path)[0], 404)

    def test_work_can_be_seen_and_changed(self) -> None:
        threads: list[dict[str, object]] = json.loads(self.visit("GET", "/api/work")[1])["threads"]
        self.assertEqual([(t["id"], t["messages"], t["quiet_for"]) for t in threads], [("t2", 2, 0), ("t1", 1, 2)])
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
        busy = WebServer(self.server.api, port=0)  # it listens, but has not begun to answer
        self.addCleanup(busy.server_close)
        for _ in range(40):
            self.addCleanup(create_connection(("127.0.0.1", busy.server_port), timeout=0.5).close)

    def test_mistakes_are_explained(self) -> None:
        for status, body in (self.visit("GET", "/api/thread"), self.visit("GET", "/api/thread?id=zz"), self.change("pin", id="t1"), self.change("agree", id="zz")):
            with self.subTest(body):
                self.assertEqual(status, 400)
                self.assertTrue(json.loads(body)["error"])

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
