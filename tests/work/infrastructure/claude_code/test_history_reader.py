import json
import tempfile
import unittest
from pathlib import Path

from second_self.work.infrastructure.claude_code.history_reader import ClaudeCodeHistory


def record(kind: str, uid: str, content: object, **more: object) -> dict[str, object]:
    message = {"content": content}
    return {"type": kind, "uuid": uid, "timestamp": "2026-12-01T10:00:00Z", "cwd": "D:\\app", "message": message, **more}


def tool(uid: str, name: str, **given: str) -> dict[str, object]:
    return {"type": "tool_use", "id": uid, "name": name, "input": given}


class HistoryReaderTest(unittest.TestCase):
    def test_a_session_becomes_turns(self) -> None:
        edit = tool("x", "Edit", file_path="D:\\app\\login.py")
        lines = [
            record("user", "u1", "fix it, password = hunter2", origin={"kind": "human"}),
            record("assistant", "a1", [edit, tool("y", "Bash", command="pytest -q")]),
            record("user", "r1", [{"type": "tool_result", "tool_use_id": "y", "is_error": True}]),
            record("assistant", "a2", [{"type": "text", "text": "Tests fail"}, tool("z", "Bash", command="git commit -m x")]),
            {"type": "ai-title", "aiTitle": "Login fix"},
        ]
        with tempfile.TemporaryDirectory() as folder:
            for copy in ("one", "two"):  # a resumed session repeats the same records
                path = Path(folder, "app", f"{copy}.jsonl")
                path.parent.mkdir(exist_ok=True)
                path.write_text("\n".join(map(json.dumps, lines)) + "\nnot json", encoding="utf-8")
            turns = ClaudeCodeHistory(Path(folder)).read()
        self.assertEqual(len(turns), 1)
        got = turns[0]
        self.assertNotIn("hunter2", got.text)
        self.assertEqual(got.files["d:/app/login.py"], 1.0)
        self.assertEqual((got.commits, got.tests_failing, got.title, got.project), (1, True, "Login fix", "d:/app"))
        self.assertEqual(got.reply, "Tests fail")
