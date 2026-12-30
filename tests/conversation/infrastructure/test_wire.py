import json
import unittest

from second_self.conversation.domain.models.diff import Diff
from second_self.conversation.domain.models.ids import RequestId, StepId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.models.option import Option
from second_self.conversation.domain.models.question import Question
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.step import Step
from second_self.conversation.infrastructure.claude_code.wire import Wire
from tests.conversation.fakes import Heard

EDIT = {"file_path": "D:\\shop\\price.py", "old_string": "a = 1\nb = 2", "new_string": "a = 1\nb = 3\nc = 4"}
CHANGE = Diff((" a = 1", "-b = 2", "+b = 3", "+c = 4"), added=2, removed=1)


class WireTest(unittest.TestCase):
    def setUp(self) -> None:
        self.heard = Heard()
        self.wire = Wire(self.heard)

    def hear(self, **said: object) -> str | None:
        return self.wire.hear(json.dumps(said))

    def says(self, *blocks: dict[str, object], kind: str = "assistant") -> None:
        self.hear(type=kind, message={"role": kind, "content": list(blocks)})

    def test_an_answer_with_a_step(self) -> None:
        self.hear(type="system", subtype="init", session_id="s1", permissionMode="auto")
        self.hear(type="stream_event", event={"type": "content_block_delta", "delta": {"type": "text_delta", "text": "Hel"}})
        self.says({"type": "text", "text": "Hello"})
        self.says({"type": "tool_use", "id": "t1", "name": "Edit", "input": EDIT})
        self.says({"type": "tool_result", "tool_use_id": "t1", "content": [{"type": "text", "text": "Saved"}]}, kind="user")
        self.hear(type="result", subtype="success", is_error=False, result="Hello")
        self.assertEqual(self.heard.all, [
            ("switched", Mode.AUTO), ("began", "s1"), ("wrote", "Hel"), ("answered", "Hello"),
            ("step", Step(StepId("t1"), "Edit price.py", "D:\\shop\\price.py", CHANGE)),
            ("ended", "t1", "Saved", False), ("finished", ""),
        ])  # fmt: skip

    def test_what_is_not_for_the_developer_is_passed_over(self) -> None:
        self.assertIsNone(self.wire.hear("not json"))
        self.assertIsNone(self.wire.hear("[1]"))
        self.hear(type="something_new", value=1)
        self.hear(type="assistant", parent_tool_use_id="t1", message={"content": [{"type": "text", "text": "To Claude"}]})
        self.says({"type": "thinking", "thinking": "Hm"})
        self.assertEqual(self.heard.all, [])

    def test_a_command_that_answers_by_itself(self) -> None:
        self.wire.say("/context")
        self.hear(type="result", is_error=False, result="12% used")
        self.assertEqual(self.heard.all, [("answered", "12% used"), ("finished", "")])

    def test_a_problem_is_passed_on(self) -> None:
        self.hear(type="result", is_error=True, result="Limit reached")
        self.hear(type="result", is_error=True)
        self.hear(type="control_response", response={"subtype": "error", "error": "No auto mode here"})
        self.assertEqual(self.heard.all, [
            ("finished", "Limit reached"), ("finished", "Claude stopped because of an error."), ("noted", "No auto mode here"),
        ])  # fmt: skip

    def test_permission_is_asked_and_given(self) -> None:
        suggestion = {"type": "addRules", "rules": [], "destination": "localSettings"}
        self.hear(type="control_request", request_id="r1", request={
            "subtype": "can_use_tool", "tool_name": "Edit", "input": EDIT, "permission_suggestions": [suggestion],
        })  # fmt: skip
        self.assertEqual(self.heard.all, [
            ("asked", Request(RequestId("r1"), "Edit price.py", "D:\\shop\\price.py", CHANGE, can_remember=True)),
        ])  # fmt: skip
        sent = json.loads(self.wire.allow(RequestId("r1"), {}, remember=True))
        # For this chat only: nothing may be written into the settings of the project.
        self.assertEqual(sent["response"], {"subtype": "success", "request_id": "r1", "response": {
            "behavior": "allow", "updatedInput": EDIT, "updatedPermissions": [suggestion | {"destination": "session"}],
        }})  # fmt: skip

    def test_permission_is_refused_or_withdrawn(self) -> None:
        sent = json.loads(self.wire.refuse(RequestId("r1"), "Not now"))
        self.assertEqual(sent["response"]["response"], {"behavior": "deny", "message": "Not now"})
        self.hear(type="control_cancel_request", request_id="r2")
        self.assertEqual(self.heard.all, [("withdrew", "r2")])

    def test_questions_and_plans(self) -> None:
        asked = {"questions": [{"question": "Tea?", "multiSelect": True, "options": [{"label": "Green", "description": "Fresh"}]}]}
        self.hear(type="control_request", request_id="r1", request={"subtype": "can_use_tool", "tool_name": "AskUserQuestion", "input": asked})
        self.hear(type="control_request", request_id="r2", request={"subtype": "can_use_tool", "tool_name": "ExitPlanMode", "input": {"plan": "# Tea"}})
        self.says({"type": "tool_use", "id": "t1", "name": "AskUserQuestion", "input": asked})  # is shown as a request already
        self.assertEqual(self.heard.all, [
            ("asked", Request(RequestId("r1"), "Claude wants to know", questions=(Question("Tea?", (Option("Green", "Fresh"),), several=True),))),
            ("asked", Request(RequestId("r2"), "Claude has a plan", plan="# Tea")),
        ])  # fmt: skip
        sent = json.loads(self.wire.allow(RequestId("r1"), {"Tea?": "Green"}, remember=False))
        self.assertEqual(sent["response"]["response"]["updatedInput"], asked | {"answers": {"Tea?": "Green"}})

    def test_what_it_cannot_do_is_answered_too(self) -> None:
        reply = self.hear(type="control_request", request_id="r1", request={"subtype": "elicitation"})
        self.assertEqual(json.loads(reply or "{}")["response"]["subtype"], "error")

    def test_what_the_developer_types_is_signed_as_theirs(self) -> None:
        self.assertEqual(json.loads(self.wire.say("Grüße\n")), {
            "type": "user", "message": {"role": "user", "content": "Grüße\n"}, "origin": {"kind": "human"},
        })  # fmt: skip
        self.assertEqual(self.wire.say("a\nb").count("\n"), 1)  # one line for one message
        self.assertEqual(json.loads(self.wire.switch(Mode.ASK))["request"], {"subtype": "set_permission_mode", "mode": "default"})
        self.assertEqual(json.loads(self.wire.stop())["request"], {"subtype": "interrupt"})


if __name__ == "__main__":
    unittest.main()
