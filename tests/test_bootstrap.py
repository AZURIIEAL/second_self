import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from second_self.bootstrap import main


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
        (self.history / "app" / "one.jsonl").write_text(json.dumps(prompt), encoding="utf-8")
        self.assertEqual(self.run_command("sync"), "1 new messages\n")
        self.assertIn("You are on: build the login page  [app]", self.run_command("now"))
        self.assertEqual(self.run_command("rename", "abc", "Login"), "")
        self.assertIn("abc123  100%  app: Login  (1 msg)", self.run_command("threads"))
        with self.assertRaisesRegex(SystemExit, "No thread starts with 'zzz'."):
            self.run_command("show", "zzz")
