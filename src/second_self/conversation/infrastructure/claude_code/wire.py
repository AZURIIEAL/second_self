import json
from collections.abc import Mapping
from typing import Final

from second_self.conversation.domain.models.ids import RequestId, SessionId, StepId
from second_self.conversation.domain.models.mode import Mode
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.ports.listener import Listener
from second_self.conversation.infrastructure.claude_code.raw import Raw, mapping, mappings, text
from second_self.conversation.infrastructure.claude_code.tools import ASKS, PLANS, describe, diff_of, output_of, questions_of, step_of

_NAMES: Final = {Mode.AUTO: "auto", Mode.ASK: "default", Mode.PLAN: "plan"}
_MODES: Final = {name: mode for mode, name in _NAMES.items()}
_SHORTER: Final = "The conversation got long, so Claude goes on with a summary of the earlier part."


class Wire:
    """The language of Claude Code: one line of JSON for everything that happens, in both directions.

    The things it says about itself are not promised to stay the same. What is not
    understood is therefore passed over, and only this file and `tools` know the words.
    """

    def __init__(self, listener: Listener) -> None:
        self._listener = listener
        self._asked: dict[str, Raw] = {}  # what it wants to do, for every request that is open
        self._spoke = False  # has it written anything since it was asked?

    # What it hears. Each of these is one line to send.

    def say(self, words: str) -> str:
        self._spoke = False
        # The sign says that a person typed this, so that it is remembered as theirs.
        return _line(type="user", message={"role": "user", "content": words}, origin={"kind": "human"})

    def stop(self) -> str:
        return _line(type="control_request", request_id="stop", request={"subtype": "interrupt"})

    def switch(self, mode: Mode) -> str:
        return _line(
            type="control_request", request_id="mode", request={"subtype": "set_permission_mode", "mode": _NAMES[mode]}
        )

    def allow(self, id: RequestId, answers: Mapping[str, str], remember: bool) -> str:
        asked = self._asked.pop(id, {})
        given = dict(mapping(asked.get("input")))
        if answers:
            given["answers"] = dict(answers)
        response: dict[str, object] = {"behavior": "allow", "updatedInput": given}
        if remember:  # for this chat only: Claude itself may suggest to change the settings of the project
            suggested = mappings(asked.get("permission_suggestions"))
            response["updatedPermissions"] = [{**one, "destination": "session"} for one in suggested]
        return _response(id, response)

    def refuse(self, id: RequestId, why: str) -> str:
        self._asked.pop(id, None)
        return _response(id, {"behavior": "deny", "message": why})

    # What it says.

    def hear(self, line: str) -> str | None:
        """Tell the listener. Returns what has to be sent back at once, which is rare."""
        try:
            found: object = json.loads(line)
        except ValueError:
            return None
        said = mapping(found)
        if said.get("parent_tool_use_id"):
            return None  # a helper is talking to Claude, not to the developer
        match said.get("type"):
            case "system":
                self._about_itself(said)
            case "stream_event":
                delta = mapping(mapping(said.get("event")).get("delta"))
                if delta.get("type") == "text_delta":
                    self._listener.wrote(text(delta.get("text")))
            case "assistant":
                self._spoke = True
                self._said(said)
            case "user":
                for block in _blocks(said):
                    if block.get("type") == "tool_result":
                        id = StepId(text(block.get("tool_use_id")))
                        self._listener.step_ended(id, output_of(block), block.get("is_error") is True)
            case "control_request":
                return self._requested(text(said.get("request_id")), mapping(said.get("request")))
            case "control_cancel_request":
                self._asked.pop(text(said.get("request_id")), None)
                self._listener.withdrew(RequestId(text(said.get("request_id"))))
            case "control_response":
                if problem := text(mapping(said.get("response")).get("error")):
                    self._listener.noted(problem)
            case "result":
                self._ended(said)
        return None

    def _about_itself(self, said: Raw) -> None:
        if mode := text(said.get("permissionMode")):
            self._listener.switched(_MODES.get(mode, Mode.ASK))
        match said.get("subtype"):
            case "init":
                self._listener.began(SessionId(text(said.get("session_id"))))
            case "compact_boundary":
                self._listener.noted(_SHORTER)

    def _said(self, said: Raw) -> None:
        for block in _blocks(said):
            if block.get("type") == "text":
                self._listener.answered(text(block.get("text")))
            elif block.get("type") == "tool_use" and block.get("name") not in (ASKS, PLANS):
                self._listener.step_began(step_of(block))

    def _requested(self, id: str, asked: Raw) -> str | None:
        if asked.get("subtype") != "can_use_tool":
            problem = "Second Self cannot do this."
            return _line(type="control_response", response={"subtype": "error", "request_id": id, "error": problem})
        self._asked[id] = asked
        name, given = text(asked.get("tool_name")), mapping(asked.get("input"))
        if name == ASKS:
            request = Request(RequestId(id), "Claude wants to know", questions=questions_of(given, {}))
        elif name == PLANS:
            request = Request(RequestId(id), "Claude has a plan", plan=text(given.get("plan")))
        else:
            title, detail = describe(name, given)
            remember = bool(mappings(asked.get("permission_suggestions")))
            request = Request(RequestId(id), title, detail, diff_of(name, given), can_remember=remember)
        self._listener.asked(request)
        return None

    def _ended(self, said: Raw) -> None:
        self._asked.clear()
        result = text(said.get("result"))
        failed = said.get("is_error") is True
        if result and not failed and not self._spoke:
            self._listener.answered(result)  # some commands answer without Claude, such as /context
        self._listener.finished((result or "Claude stopped because of an error.") if failed else "")


def _blocks(said: Raw) -> list[Raw]:
    return mappings(mapping(said.get("message")).get("content"))


def _response(id: str, response: Raw) -> str:
    return _line(type="control_response", response={"subtype": "success", "request_id": id, "response": response})


def _line(**said: object) -> str:
    return json.dumps(said, ensure_ascii=False) + "\n"
