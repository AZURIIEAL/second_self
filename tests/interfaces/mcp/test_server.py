import io
import json
import unittest
from collections.abc import Mapping
from contextlib import redirect_stderr

from second_self.interfaces.arguments import required_text
from second_self.interfaces.mcp.models.tool import Tool
from second_self.interfaces.mcp.models.tool_description import ToolDescription
from second_self.interfaces.mcp.server import McpServer
from second_self.work.application.errors import WorkError

NOW = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}


class Echo(Tool):
    @property
    def description(self) -> ToolDescription:
        return ToolDescription("echo", "Echo", "Says it back.", {"text": {"type": "string"}}, ("text",))

    def call(self, given: Mapping[str, object]) -> str:
        text = required_text(given, "text")
        if text == "nobody":
            raise WorkError("No thread starts with 'nobody'.")
        if text == "crash":
            raise ZeroDivisionError
        return f"{text} ✓\nsecond line"


class ServerTest(unittest.TestCase):
    def talk(self, *messages: object) -> list[dict[str, object]]:
        """Everything the server answers, checked to be one JSON message on each line."""
        incoming = b"".join((m if isinstance(m, bytes) else json.dumps(m).encode()) + b"\n" for m in messages)
        outgoing = io.BytesIO()
        with redirect_stderr(io.StringIO()):
            McpServer([Echo()], lambda: "Hello").serve(io.BytesIO(incoming), outgoing)
        answers: list[dict[str, object]] = [json.loads(line) for line in outgoing.getvalue().splitlines()]
        return answers

    def ask(self, method: str, params: Mapping[str, object] | None = None) -> dict[str, object]:
        (answer,) = self.talk({"jsonrpc": "2.0", "id": 7, "method": method, "params": params or {}})
        self.assertEqual((answer["jsonrpc"], answer["id"]), ("2.0", 7))
        return answer

    def result(self, method: str, params: Mapping[str, object] | None = None) -> dict[str, object]:
        result = self.ask(method, params)["result"]
        assert isinstance(result, dict)
        return result

    def error(self, method: str, params: Mapping[str, object] | None = None) -> object:
        error = self.ask(method, params)["error"]
        assert isinstance(error, dict)
        return error["code"]

    def test_an_older_agent_shakes_hands(self) -> None:
        for asked, given in (("2025-06-18", "2025-06-18"), ("2024-11-05", "2024-11-05"), ("1999-01-01", "2025-11-25")):
            result = self.result("initialize", {"protocolVersion": asked, "capabilities": {}})
            self.assertEqual(result["protocolVersion"], given)
            self.assertEqual(result["instructions"], "Hello")
        self.assertEqual(self.talk({"jsonrpc": "2.0", "method": "notifications/initialized"}), [])
        self.assertEqual(set(self.result("tools/list")), {"tools"})

    def test_a_current_agent_needs_no_handshake(self) -> None:
        found = self.result("server/discover", {"_meta": NOW})
        self.assertEqual((found["instructions"], found["cacheScope"]), ("Hello", "private"))
        self.assertEqual((found["resultType"], found["capabilities"]), ("complete", {"tools": {}}))
        tools = self.result("tools/list", {"_meta": NOW})
        self.assertEqual((tools["resultType"], tools["cacheScope"]), ("complete", "public"))
        self.assertEqual(self.result("tools/call", {"name": "echo", "arguments": {"text": "a"}, "_meta": NOW})["resultType"], "complete")

    def test_an_unknown_version_is_refused_with_the_known_ones(self) -> None:
        answer = self.ask("tools/list", {"_meta": {**NOW, "io.modelcontextprotocol/protocolVersion": "2099-01-01"}})
        error = answer["error"]
        assert isinstance(error, dict)
        self.assertEqual((error["code"], error["data"]["requested"]), (-32022, "2099-01-01"))
        self.assertIn("2026-07-28", error["data"]["supported"])

    def test_a_tool_answers_in_text(self) -> None:
        result = self.result("tools/call", {"name": "echo", "arguments": {"text": "hello"}})
        self.assertEqual(result, {"content": [{"type": "text", "text": "hello ✓\nsecond line"}], "isError": False})

    def test_the_agent_can_read_what_it_did_wrong(self) -> None:
        for given, said in (({"text": "nobody"}, "No thread"), ({}, "'text' is needed"), ({"text": 3}, "has to be text")):
            result = self.result("tools/call", {"name": "echo", "arguments": given})
            self.assertTrue(result["isError"])
            self.assertIn(said, json.dumps(result))

    def test_mistakes_in_the_protocol(self) -> None:
        self.assertEqual(self.error("tools/call", {"name": "nope"}), -32602)
        self.assertEqual(self.error("resources/list"), -32601)
        self.assertEqual(self.result("ping"), {})

    def test_it_keeps_going_after_anything(self) -> None:
        call = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "echo", "arguments": {"text": "crash"}}}
        answers = self.talk(b"not json", b"", b"[]", b"\xff\xfe", {"method": 3}, call, {"jsonrpc": "2.0", "id": 2, "method": "ping"})
        codes = [error["code"] if isinstance(error := answer.get("error"), dict) else None for answer in answers]
        self.assertEqual(codes, [-32700, -32600, -32700, -32600, -32603, None])
