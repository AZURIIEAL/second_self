import json
import tempfile
import unittest
from pathlib import Path

from second_self.conversation.domain.models.answer import Answer
from second_self.conversation.domain.models.ids import SessionId
from second_self.conversation.domain.models.note import Note
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.said import Said
from second_self.conversation.domain.models.step import Step
from second_self.conversation.domain.models.step_state import StepState
from second_self.conversation.infrastructure.claude_code.transcripts import ClaudeCodeTranscripts

HUMAN = {"kind": "human"}


def typed(content: object, **more: object) -> dict[str, object]:
    return {"type": "user", "cwd": "D:\\shop", "origin": HUMAN, "message": {"content": content}} | more


def did(*blocks: dict[str, object]) -> dict[str, object]:
    return {"type": "assistant", "message": {"content": list(blocks)}}


class TranscriptsTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.history = Path(folder.name)
        (self.history / "d--shop").mkdir()

    def keep(self, *records: dict[str, object], end: str = "") -> None:
        lines = "".join(json.dumps(record) + "\n" for record in records)
        (self.history / "d--shop" / "s1.jsonl").write_text(lines + end, encoding="utf-8")

    def test_a_conversation_is_read_back(self) -> None:
        question = {"questions": [{"question": "Tea?", "options": [{"label": "Green"}, {"label": "Black"}]}]}
        self.keep(
            typed("<ide_opened_file>The user opened a.py</ide_opened_file>\nFix the price"),
            did({"type": "text", "text": "I look."}),
            did({"type": "tool_use", "id": "t1", "name": "Read", "input": {"file_path": "price.py"}}),
            typed([{"type": "tool_result", "tool_use_id": "t1", "content": "p = 1"}]),
            {"type": "attachment", "attachment": {"type": "queued_command", "prompt": "Hurry", "origin": HUMAN}},
            did({"type": "tool_use", "id": "t2", "name": "AskUserQuestion", "input": question}),
            typed([{"type": "tool_result", "tool_use_id": "t2"}], toolUseResult={"answers": {"Tea?": "Green"}}),
            did({"type": "tool_use", "id": "t3", "name": "Bash", "input": {"command": "x"}}),
            {"type": "ai-title", "aiTitle": "The price"},
            end='{"type": "user", "mess',
        )
        past = ClaudeCodeTranscripts(self.history).find(SessionId("s1"))
        assert past is not None
        self.assertEqual((past.folder, past.name), ("D:\\shop", "The price"))
        said, answer, read, hurry, asked, cut = past.entries
        self.assertEqual((said, answer, hurry), (Said("Fix the price"), Answer("I look."), Said("Hurry")))
        assert isinstance(read, Step) and isinstance(asked, Request) and isinstance(cut, Step)
        self.assertEqual((read.output, read.state, cut.state), ("p = 1", StepState.DONE, StepState.STOPPED))
        self.assertEqual(asked.questions[0].picked, "Green")

    def test_only_what_the_developer_said_is_shown_as_theirs(self) -> None:
        self.keep(
            typed('Hello\n<pasted_content id="1">x = 1</pasted_content id="1">'),
            typed("A summary", isCompactSummary=True),
            typed("From a helper", isSidechain=True),
            typed("A task ended", origin={"kind": "task-notification"}),
            typed("<system-reminder>Be kind</system-reminder>"),
            typed([{"type": "text", "text": "[Request interrupted by user]"}]),
            typed("<command-name>/compact</command-name>\n<command-args>short</command-args>"),
        )
        past = ClaudeCodeTranscripts(self.history).find(SessionId("s1"))
        assert past is not None
        self.assertEqual((past.entries, past.name), ((Said("Hello\nx = 1"), Said("/compact short")), "Hello"))

    def test_a_very_long_one_shows_its_end(self) -> None:
        self.keep(*(typed(str(n)) for n in range(1000)))
        past = ClaudeCodeTranscripts(self.history).find(SessionId("s1"))
        assert past is not None
        self.assertEqual((len(past.entries), past.entries[-1]), (301, Said("999")))
        self.assertIsInstance(past.entries[0], Note)

    def test_an_id_cannot_lead_anywhere_else(self) -> None:
        self.keep(typed("Hello"))
        for id in ("../d--shop/s1", "*", "s2", ""):
            with self.subTest(id):
                self.assertIsNone(ClaudeCodeTranscripts(self.history).find(SessionId(id)))


if __name__ == "__main__":
    unittest.main()
