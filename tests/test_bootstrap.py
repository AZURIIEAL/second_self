import io
import json
import os
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from second_self.bootstrap import database_file, main
from second_self.character.domain.models.evidence import Evidence
from second_self.character.domain.models.trait import Trait
from second_self.character.infrastructure.sqlite.trait_repository import SqliteTraitRepository
from second_self.work.infrastructure.sqlite.database import connect


class BootstrapTest(unittest.TestCase):
    """The real parts, working together from the command line to the database."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.history = Path(folder.name, "history")
        (self.history / "app").mkdir(parents=True)
        environment = patch.dict(os.environ, {"SECOND_SELF_HOME": str(Path(folder.name, "data"))})
        environment.start()
        self.addCleanup(environment.stop)

    def run_command(self, *typed: str) -> str:
        with redirect_stdout(io.StringIO()) as printed:
            main(["--source", str(self.history), *typed])
        return printed.getvalue()

    def test_from_history_to_answer(self) -> None:
        with self.assertRaisesRegex(SystemExit, "Nothing here yet. Run: second-self sync"):
            self.run_command("now")
        prompt = {
            "type": "user", "uuid": "abc123def", "timestamp": "2026-12-01T10:00:00Z", "cwd": "D:\\app",
            "origin": {"kind": "human"}, "message": {"content": "build the login page"},
        }  # fmt: skip
        reply = {
            "type": "assistant", "uuid": "r1", "timestamp": "2026-12-01T10:01:00Z", "cwd": "D:\\app",
            "message": {"content": [{"type": "text", "text": "Built it with a session cookie, which is simpler than tokens."}]},
        }  # fmt: skip
        (self.history / "app" / "one.jsonl").write_text(f"{json.dumps(prompt)}\n{json.dumps(reply)}", encoding="utf-8")
        self.assertEqual(self.run_command("sync"), "1 new messages\n")
        self.assertIn("You are on: build the login page  [app]", self.run_command("now"))
        self.assertEqual(self.run_command("rename", "abc", "Login"), "")
        self.assertIn("abc123  100%  app: Login  (1 msg)", self.run_command("threads"))
        with self.assertRaisesRegex(SystemExit, "No thread starts with 'zzz'."):
            self.run_command("show", "zzz")
        self.assertIn("simpler than tokens", self.run_command("context"))
        self.assertIn("Login [id abc123de]", self.run_command("search", "sesion", "cookie"))
        call = {"name": "recall_work", "arguments": {"id": "abc"}}
        asked = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": call}).encode()
        answers = io.BytesIO()
        with patch("sys.stdin", io.TextIOWrapper(io.BytesIO(asked))), patch("sys.stdout", io.TextIOWrapper(answers)):
            main(["--source", str(self.history), "mcp"])
            self.assertIn(b"simpler than tokens", answers.getvalue())

    def test_what_is_known_about_the_developer_is_theirs_to_judge(self) -> None:
        with closing(connect(database_file())) as db:
            SqliteTraitRepository(db).save(Trait("abc123", "Likes tabs", (Evidence("m1", "s1", 0.0, "use tabs please"),)))
        self.assertIn("Likes tabs [id abc123] (noticed; shown once)", self.run_command("me"))
        self.assertIn("(earned; confirmed by the developer)", self.run_command("correct", "abc", "Likes spaces"))
        self.assertIn("Likes spaces", self.run_command("me"))
        self.assertIn("not to be learned again: Likes spaces", self.run_command("reject", "abc"))
        self.assertEqual(self.run_command("me"), "Nothing is known about the developer yet.\n")
        with self.assertRaisesRegex(SystemExit, "No trait starts with 'zzz'."):
            self.run_command("agree", "zzz")
