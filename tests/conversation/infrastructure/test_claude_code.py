import os
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from time import monotonic, sleep
from unittest.mock import patch

from second_self.conversation.application.errors import ConversationError
from second_self.conversation.domain.models.ids import SessionId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.infrastructure.claude_code.claude_code import ClaudeCode
from second_self.conversation.infrastructure.claude_code.line import ClaudeCodeLine
from tests.conversation.fakes import Heard

# A program that talks like Claude Code: it says how it was started, and repeats what it hears.
PROGRAM = """
import json, os, sys
def say(**said): print(json.dumps(said), flush=True)
say(type="system", subtype="init", session_id=os.environ.get("CLAUDE_CODE_ENTRYPOINT", ""))
for line in sys.stdin:
    text = json.loads(line)["message"]["content"]
    if text == "crash": sys.exit("Out of tea")
    say(type="assistant", message={"content": [{"type": "text", "text": text}]})
"""


class ClaudeCodeTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.heard = Heard()

    def open(self) -> ClaudeCodeLine:
        environment = dict(os.environ) | {"CLAUDE_CODE_ENTRYPOINT": "second-self", "PYTHONUTF8": "1"}
        line = ClaudeCodeLine([sys.executable, "-c", PROGRAM], self.folder, environment, self.heard)
        self.addCleanup(line.close)
        return line

    def wait_for(self, *last: object) -> None:
        self.until(lambda: self.heard.all[-1:] == [last])

    def until(self, true: Callable[[], bool]) -> None:
        end = monotonic() + 10
        while not true():
            self.assertLess(monotonic(), end, self.heard.all)
            sleep(0.01)

    def test_words_go_there_and_back(self) -> None:
        line = self.open()
        line.say("Grüße 🍵")
        self.wait_for("answered", "Grüße 🍵")
        self.assertEqual(self.heard.all[0], ("began", "second-self"))
        line.close()
        self.assertEqual(self.heard.all[-1], ("hung up", "Claude Code has ended."))
        line.say("Anybody?")  # nobody is there, and nothing breaks
        line.close()

    def test_the_reason_is_told_when_it_ends_by_itself(self) -> None:
        self.open().say("crash")
        self.wait_for("hung up", "Out of tea")

    def test_how_it_is_started(self) -> None:
        inherited = {"PATH": "p", "CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "x", "CLAUDE_CODE_ENTRYPOINT": "cli", "CLAUDE_CODE_USE_BEDROCK": "1"}
        with patch(f"{ClaudeCode.__module__}.ClaudeCodeLine") as line, patch.dict(os.environ, inherited, clear=True):
            claude = ClaudeCode(lambda: "claude")
            claude.open(self.folder, Mode.ASK, None, False, self.heard)
            claude.open(self.folder, Mode.PLAN, SessionId("s1"), True, self.heard)
        (first, folder, environment, _), (second, *_) = (call.args for call in line.call_args_list)
        self.assertEqual((first[0], folder), ("claude", self.folder))
        self.assertEqual(first[first.index("--permission-mode") + 1], "manual")
        self.assertFalse([word for word in first if "resume" in word or "bypass" in word or "skip" in word])
        self.assertEqual(second[-3:], ["plan", "--resume=s1", "--fork-session"])
        # The session that started this program is not the one of the chat, but the login is the same.
        self.assertEqual(environment, {
            "PATH": "p", "CLAUDE_CODE_USE_BEDROCK": "1", "CLAUDE_CODE_ENTRYPOINT": "second-self", "MCP_CONNECTION_NONBLOCKING": "0",
        })  # fmt: skip

    def test_without_claude_code_there_is_an_explanation(self) -> None:
        for find in (lambda: None, lambda: str(Path(self.folder, "nothing"))):
            with self.assertRaises(ConversationError):
                ClaudeCode(find).open(self.folder, Mode.AUTO, None, False, self.heard)


if __name__ == "__main__":
    unittest.main()
