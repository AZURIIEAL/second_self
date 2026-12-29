"""Turn one raw line of Claude Code history into a record.

This is the only file that knows how Claude Code writes its history.
"""

import json
from collections.abc import Iterator, Mapping
from typing import TypeAlias

from second_self.work.infrastructure.claude_code.models.record import Block, Record
from second_self.work.infrastructure.claude_code.models.text_block import TextBlock
from second_self.work.infrastructure.claude_code.models.tool_call import ToolCall
from second_self.work.infrastructure.claude_code.models.tool_result import ToolResult

Raw: TypeAlias = Mapping[str, object]


def parse_record(line: str) -> Record | None:
    """The record on this line, or None when it cannot be read."""
    try:
        found: object = json.loads(line)
    except json.JSONDecodeError:
        return None
    if not isinstance(found, dict):
        return None
    raw: Raw = found
    kind = _text(raw.get("type"))
    blocks = tuple(_blocks(raw))
    return Record(
        kind=kind,
        id=_text(raw.get("uuid")),
        timestamp=_text(raw["timestamp"]) if "timestamp" in raw else None,
        folder=_text(raw.get("cwd")),
        branch=_text(raw.get("gitBranch")),
        blocks=blocks,
        title=_text(raw.get("aiTitle")) if kind == "ai-title" else "",
        is_prompt=kind == "user" and not any(isinstance(b, ToolResult) for b in blocks) and _is_human(raw),
        is_side_task=bool(raw.get("isSidechain")),
    )


def _is_human(raw: Raw) -> bool:
    if any(raw.get(sign) for sign in ("isMeta", "isSidechain", "isCompactSummary")):
        return False
    # Older versions wrote no origin. Newer ones say who sent the message.
    if "turnOrigin" in raw or "origin" in raw:
        origin = raw.get("origin")
        return (origin.get("kind") if isinstance(origin, dict) else origin) == "human"
    return "promptSource" in raw


def _blocks(raw: Raw) -> Iterator[Block]:
    content = _mapping(raw.get("message")).get("content")
    if isinstance(content, str):
        yield TextBlock(content)
    elif isinstance(content, list):
        for item in content:
            block = _block(_mapping(item))
            if block:
                yield block


def _block(raw: Raw) -> Block | None:
    match raw.get("type"):
        case "text":
            return TextBlock(_text(raw.get("text")))
        case "tool_use":
            given = _mapping(raw.get("input"))
            command = given.get("command")
            return ToolCall(
                id=_text(raw.get("id")),
                name=_text(raw.get("name")),
                path=_text(given.get("file_path") or given.get("notebook_path")),
                command=command if isinstance(command, str) else None,
            )
        case "tool_result":
            return ToolResult(_text(raw.get("tool_use_id")), bool(raw.get("is_error")))
        case _:
            return None


def _mapping(value: object) -> Raw:
    return value if isinstance(value, dict) else {}


def _text(value: object) -> str:
    return str(value or "")
