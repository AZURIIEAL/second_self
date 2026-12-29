import json
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from second_self.work.domain.models.choice import Choice
from second_self.work.domain.models.turn import Turn
from second_self.work.infrastructure.claude_code.history_reader import ClaudeCodeHistory
from second_self.work.infrastructure.sqlite.bookmarks import SqliteBookmarks
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository


def record(kind: str, uid: str, content: object, **more: object) -> dict[str, object]:
    known = {"type": kind, "uuid": uid, "timestamp": "2026-12-01T10:00:00Z", "cwd": "D:\\app"}
    return {**known, "message": {"content": content}, **more}


def tool(uid: str, name: str, **given: str) -> dict[str, object]:
    return {"type": "tool_use", "id": uid, "name": name, "input": given}


def prompt(uid: str, said: str, **more: object) -> dict[str, object]:
    return record("user", uid, said, origin={"kind": "human"}, **more)


class HistoryReaderTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.db = self.enterContext(closing(connect(Path(":memory:"))))
        self.history = ClaudeCodeHistory(self.folder, SqliteBookmarks(self.db))

    def write(self, session: str, *lines: dict[str, object]) -> None:
        path = self.folder / "app" / f"{session}.jsonl"
        path.parent.mkdir(exist_ok=True)
        with path.open("a", encoding="utf-8") as file:
            file.write("".join(json.dumps(line) + "\n" for line in lines) + "not json\n")

    def sync(self) -> list[Turn]:
        turns = self.history.read()
        SqliteTurnRepository(self.db).save(turns)
        self.history.confirm()
        return turns

    def test_a_session_becomes_turns(self) -> None:
        edit = tool("x", "Edit", file_path="D:\\app\\login.py")
        lines: list[dict[str, object]] = [
            prompt("u1", "fix it, password = hunter2"),
            record("assistant", "a1", [edit, tool("y", "Bash", command="pytest -q")]),
            record("user", "r1", [{"type": "tool_result", "tool_use_id": "y", "is_error": True}]),
            record("assistant", "a2", [{"type": "text", "text": "Tests fail"}, tool("z", "Bash", command="git commit -m x")]),
            record("assistant", "a3", [{"type": "text", "text": "Fixed, because the token = hunter2 was old"}]),
            {"type": "ai-title", "aiTitle": "Login fix"},
        ]
        for session in ("one", "two"):  # a resumed session repeats the same records
            self.write(session, *lines)
        (got,) = self.sync()
        self.assertNotIn("hunter2", got.text + got.reply + got.outcome)
        self.assertEqual((got.files["d:/app/login.py"], got.changed), (1.0, ("d:/app/login.py",)))
        self.assertEqual((got.commits, got.tests_failing, got.title, got.project), (1, True, "Login fix", "d:/app"))
        self.assertTrue(got.reply.startswith("Tests fail\nFixed"))
        self.assertTrue(got.outcome.startswith("Fixed, because"))
        self.assertFalse(got.only_memory)

    def test_a_secret_is_not_kept_in_part_where_a_text_is_cut(self) -> None:
        key = "ghp_" + "a1B2" * 9
        said = "x " * 345 + key  # the reply is cut after 700 characters, in the middle of the key
        pasted = f"<pasted_content>{'y ' * 295}{key}</pasted_content>"
        self.write("one", prompt("u1", pasted), record("assistant", "a1", [{"type": "text", "text": said}]))
        (got,) = self.sync()
        self.assertNotIn("ghp_", got.text + got.reply + got.outcome)

    def test_what_the_developer_chose_is_kept(self) -> None:
        options = [{"label": "SQLite (Recommended)"}, {"label": "Postgres"}]
        asked = [{"question": "Which database?", "options": options}, {"question": "Which port?", "options": []}]
        result = {"questions": asked, "answers": {"Which database?": "Postgres"}}
        answer = record("user", "r1", [{"type": "tool_result", "tool_use_id": "x"}], toolUseResult=result)
        self.write("one", prompt("u1", "set up storage"), record("assistant", "a1", [tool("x", "AskUserQuestion")]), answer)
        (got,) = self.sync()
        self.assertEqual(got.choices, (Choice("Which database?", ("SQLite (Recommended)", "Postgres"), "Postgres"),))
        self.assertEqual(SqliteTurnRepository(self.db).all(), [got])

    def test_only_news_is_read(self) -> None:
        self.write("one", prompt("u1", "first"))
        self.write("two", prompt("u2", "second"))
        self.assertEqual(len(self.sync()), 2)
        self.assertEqual(self.sync(), [])
        self.write("two", prompt("u3", "third"))
        self.assertEqual([turn.text for turn in self.sync()], ["second", "third"])

    def test_nothing_is_lost_when_storing_fails(self) -> None:
        self.write("one", prompt("u1", "first"))
        self.history.read()  # and then the machine stops, before anything is stored
        self.assertEqual([turn.text for turn in self.sync()], ["first"])

    def test_a_session_resumed_later_does_not_take_over_the_past(self) -> None:
        self.write("two", prompt("u1", "first"))
        self.sync()
        self.write("one", prompt("u1", "first"), prompt("u2", "second"))
        self.assertEqual([(turn.session, turn.text) for turn in self.sync()], [("one", "second")])

    def test_a_new_project_makes_it_look_at_the_past_again(self) -> None:
        edit = tool("x", "Edit", file_path="D:\\lib\\a.py")
        self.write("one", prompt("u1", "fix the library"), record("assistant", "a1", [edit]))
        self.assertEqual([turn.project for turn in self.sync()], ["d:/app"])
        self.write("two", prompt("u2", "hello", cwd="D:\\lib"))
        self.assertEqual([turn.project for turn in self.sync()], ["d:/lib", "d:/lib"])

    def test_asking_only_this_memory_is_noticed(self) -> None:
        ask, other = tool("x", "mcp__second-self__current_work"), tool("y", "Read", file_path="D:\\app\\a.py")
        self.write("one", prompt("u1", "what was I doing?"), record("assistant", "a1", [ask]))
        self.write("two", prompt("u2", "continue"), record("assistant", "a2", [ask, other]))
        self.assertEqual({turn.id: turn.only_memory for turn in self.sync()}, {"u1": True, "u2": False})
