import json
import unittest

from second_self.work.infrastructure.claude_code.record_parser import parse_record


def is_prompt(**fields: object) -> bool:
    record = parse_record(json.dumps({"type": "user", "message": {"content": "hi"}, **fields}))
    return record is not None and record.is_prompt


class RecordParserTest(unittest.TestCase):
    def test_only_the_developer_counts(self) -> None:
        self.assertTrue(is_prompt(origin={"kind": "human"}))
        self.assertTrue(is_prompt(promptSource="typed"))  # older history
        self.assertFalse(is_prompt())
        self.assertFalse(is_prompt(origin={"kind": "task-notification"}))
        self.assertFalse(is_prompt(origin={"kind": "human"}, isCompactSummary=True))
        self.assertFalse(is_prompt(origin={"kind": "human"}, message={"content": [{"type": "tool_result"}]}))

    def test_a_message_sent_while_the_agent_was_busy_counts(self) -> None:
        def sent(who: str) -> dict[str, object]:
            content = [{"type": "text", "text": "stop, use sqlite"}]
            return {"type": "queued_command", "prompt": content, "source_uuid": "m1", "origin": {"kind": who}}

        yours = parse_record(json.dumps({"type": "attachment", "uuid": "a1", "attachment": sent("human")}))
        assert yours is not None
        self.assertEqual((yours.is_prompt, yours.id, yours.text), (True, "m1", "stop, use sqlite"))
        for who in ("task-notification", "peer"):
            other = parse_record(json.dumps({"type": "attachment", "uuid": "a1", "attachment": sent(who)}))
            self.assertFalse(other is None or other.is_prompt)

    def test_unreadable_lines_are_skipped(self) -> None:
        for line in ("not json", "[]", "3", ""):
            self.assertIsNone(parse_record(line))

    def test_unexpected_shapes_do_not_break_it(self) -> None:
        for message in (None, "text", {"content": None}, {"content": [1, None, {"type": "image"}]}):
            record = parse_record(json.dumps({"type": "assistant", "message": message}))
            self.assertEqual(record.blocks if record else None, ())
