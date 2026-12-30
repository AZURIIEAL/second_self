import json
import os
import tempfile
import unittest
from pathlib import Path

from second_self.work.domain.models.ids import SessionId
from second_self.work.domain.models.running_agent import RunningAgent
from second_self.work.infrastructure.claude_code.process import is_running
from second_self.work.infrastructure.claude_code.running_agents import ClaudeCodeAgents


class RunningAgentsTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.sessions, self.history = Path(folder.name, "sessions"), Path(folder.name, "projects")
        self.sessions.mkdir()
        (self.history / "d--app").mkdir(parents=True)
        self.now = 1000.0
        self.open_pids = {7}

    def running(self) -> list[RunningAgent]:
        return ClaudeCodeAgents(self.sessions, self.history, lambda: self.now, self.open_pids.__contains__).running()

    def opened(self, **changes: object) -> None:
        about = {"pid": 7, "sessionId": "one", "cwd": "D:\\app", "startedAt": 5000, "statusUpdatedAt": 9000, "status": "busy"}
        (self.sessions / "7.json").write_text(json.dumps(about | changes), encoding="utf-8")

    def did(self, *blocks: dict[str, object]) -> None:
        asked = {"type": "user", "uuid": "u", "promptSource": "typed", "message": {"content": "fix it"}}
        steps = [{"type": "assistant", "uuid": "a", "message": {"content": [block]}} for block in blocks]
        lines = [json.dumps(record) for record in (asked, *steps)]
        (self.history / "d--app" / "one.jsonl").write_text("\n".join(lines), encoding="utf-8")

    def doing(self, name: str, **given: str) -> str:
        self.did({"type": "tool_use", "id": "x", "name": name, "input": given})
        return self.running()[0].doing

    def test_an_agent_at_work(self) -> None:
        self.opened()
        self.did({"type": "tool_use", "id": "x", "name": "Edit", "input": {"file_path": "D:\\app\\Login.py"}})
        self.assertEqual(self.running(), [RunningAgent(SessionId("one"), "D:\\app", True, 9.0, "Editing login.py", ())])

    def test_agents_that_are_shown_in_another_way_are_left_out(self) -> None:
        self.opened()
        ignoring = ClaudeCodeAgents(self.sessions, self.history, lambda: self.now, self.open_pids.__contains__, lambda folder: folder == "D:\\app")
        self.assertEqual((len(self.running()), ignoring.running()), (1, []))

    def test_steps_are_told_in_words(self) -> None:
        self.opened()
        self.assertEqual(self.doing("Bash", command="ls", description="List the files"), "List the files")
        self.assertEqual(self.doing("Bash", command="ls"), "Using Bash")
        self.assertEqual(self.doing("mcp__browser__take_picture"), "Using take picture")
        self.assertEqual(self.doing("Agent", description="Check the docs"), "Calling in a helper: Check the docs")
        self.did({"type": "text", "text": "Done"})
        self.assertEqual(self.running()[0].doing, "Writing to you")
        self.did()
        self.assertEqual(self.running()[0].doing, "Thinking")

    def test_secrets_are_not_shown(self) -> None:
        self.opened()
        self.assertNotIn("hunter2hunter2", self.doing("Bash", description="Log in with password=hunter2hunter2"))

    def test_it_is_the_developers_turn(self) -> None:
        self.opened(status="idle")
        self.did({"type": "text", "text": "Done"})
        self.assertEqual([(a.working, a.doing) for a in self.running()], [(False, "")])
        self.opened()
        self.assertEqual(self.doing("AskUserQuestion"), "Asking you a question")
        self.assertFalse(self.running()[0].working)

    def test_helpers_count_until_they_go_quiet(self) -> None:
        self.opened()
        self.did()
        helpers = self.history / "d--app" / "one" / "subagents"
        helpers.mkdir(parents=True)
        for name, last in (("busy", 990), ("finished", 100)):
            (helpers / f"{name}.meta.json").write_text(json.dumps({"description": f"The {name} one"}), encoding="utf-8")
            (helpers / f"{name}.jsonl").write_text("{}", encoding="utf-8")
            os.utime(helpers / f"{name}.jsonl", (last, last))
        self.assertEqual(self.running()[0].helpers, ("The busy one",))

    def test_what_is_closed_or_unreadable_is_left_out(self) -> None:
        self.opened(pid=8)
        self.assertEqual(self.running(), [])
        for broken in ("", "[]", "{}", '{"pid": 7}'):
            (self.sessions / "7.json").write_text(broken, encoding="utf-8")
            with self.subTest(broken):
                self.assertEqual(self.running(), [])

    def test_looking_at_a_program_does_not_disturb_it(self) -> None:
        self.assertTrue(is_running(os.getpid()))
        self.assertFalse(is_running(2**22 + 1))


if __name__ == "__main__":
    unittest.main()
