import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Final

from second_self.conversation.domain.models.answer import Answer
from second_self.conversation.domain.models.entry import Entry
from second_self.conversation.domain.models.ids import RequestId, SessionId, StepId
from second_self.conversation.domain.models.note import Note
from second_self.conversation.domain.models.past_session import PastSession
from second_self.conversation.domain.models.request import Request
from second_self.conversation.domain.models.said import Said
from second_self.conversation.domain.models.step import Step
from second_self.conversation.domain.models.verdict import Verdict
from second_self.conversation.domain.ports.past_sessions import PastSessions
from second_self.conversation.infrastructure.claude_code.raw import Raw, mapping, mappings, text
from second_self.conversation.infrastructure.claude_code.tools import ASKS, PLANS, output_of, questions_of, step_of

_SESSION: Final = re.compile(r"[\w-]+")
_LATEST: Final = 300  # entries: enough to see where it was, and quick to show
_EARLIER: Final = "This is the latest part. What was said before is in Memories."
_WRAPPED: Final = re.compile(
    r"<(ide_\w+|system-reminder|local-command-\w+|command-message|task-notification)\b[^>]*>.*?</\1>", re.S
)
_PASTED: Final = re.compile(r"</?pasted_content\b[^>]*>")  # the marks around it, not the text itself
_COMMAND: Final = re.compile(r"<command-name>\s*(.*?)\s*</command-name>(?:\s*<command-args>(.*?)</command-args>)?", re.S)
_INTERRUPTED: Final = re.compile(r"\[Request interrupted by user[^\]]*\]")


class ClaudeCodeTranscripts(PastSessions):
    """The conversations Claude Code has kept, also those that were held in VS Code."""

    def __init__(self, history: Path) -> None:
        self._history = history

    def find(self, id: SessionId) -> PastSession | None:
        # The id becomes part of a path, so it may not be anything else than a name.
        file = next(self._history.glob(f"*/{id}.jsonl"), None) if _SESSION.fullmatch(id) else None
        return _Reader().read(id, file) if file else None


class _Reader:
    def __init__(self) -> None:
        self._entries: list[Entry] = []
        self._places: dict[str, int] = {}  # tool call -> its entry
        self._asked: dict[str, Raw] = {}  # questions that wait for their answers
        self._folder = ""
        self._title = ""

    def read(self, id: SessionId, file: Path) -> PastSession:
        with file.open(encoding="utf-8", errors="replace") as lines:
            for line in lines:
                try:
                    found: object = json.loads(line)
                except ValueError:
                    continue  # the last line may still be being written
                self._take(mapping(found))
        entries = [entry.stopped() if isinstance(entry, Step) else entry for entry in self._entries]
        if len(entries) > _LATEST:
            entries = [Note(_EARLIER), *entries[-_LATEST:]]
        first = next((entry.text for entry in self._entries if isinstance(entry, Said)), "")
        return PastSession(id, self._folder, self._title or first.partition("\n")[0][:80], tuple(entries))

    def _take(self, record: Raw) -> None:
        self._folder = self._folder or text(record.get("cwd"))
        if any(record.get(sign) for sign in ("isSidechain", "isMeta", "isCompactSummary")):
            return
        match record.get("type"):
            case "ai-title":
                self._title = text(record.get("aiTitle"))
            case "attachment":
                sent = mapping(record.get("attachment"))
                if sent.get("type") == "queued_command":
                    self._said(sent.get("prompt"), sent.get("origin"))
            case "assistant":
                for block in _blocks(record):
                    self._answered(block)
            case "user":
                results = [block for block in _blocks(record) if block.get("type") == "tool_result"]
                for result in results:
                    self._ended(result, mapping(record.get("toolUseResult")))
                if not results:
                    self._said(mapping(record.get("message")).get("content"), record.get("origin"))

    def _said(self, content: object, origin: object) -> None:
        if origin is not None and (mapping(origin).get("kind") or origin) != "human":
            return
        typed = content if isinstance(content, str) else "\n".join(text(part.get("text")) for part in mappings(content))
        command = _COMMAND.search(typed)
        words = f"{command[1]} {command[2] or ''}" if command else _PASTED.sub("", _WRAPPED.sub("", typed))
        if words.strip() and not _INTERRUPTED.fullmatch(words.strip()):
            self._entries.append(Said(words.strip()))

    def _answered(self, block: Raw) -> None:
        id, name = text(block.get("id")), block.get("name")
        if block.get("type") == "text" and text(block.get("text")).strip():
            self._entries.append(Answer(text(block.get("text"))))
        elif block.get("type") != "tool_use":
            return
        elif name == ASKS:
            self._asked[id] = mapping(block.get("input"))
        elif name == PLANS:
            self._entries.append(Answer(text(mapping(block.get("input")).get("plan"))))
        else:
            self._places[id] = len(self._entries)
            self._entries.append(step_of(block))

    def _ended(self, result: Raw, details: Raw) -> None:
        id = text(result.get("tool_use_id"))
        failed = result.get("is_error") is True
        if id in self._asked:
            questions = questions_of(self._asked.pop(id), mapping(details.get("answers")))
            verdict = Verdict.REFUSED if failed else Verdict.ALLOWED
            self._entries.append(Request(RequestId(id), "Claude wanted to know", questions=questions, verdict=verdict))
        elif id in self._places:
            step = self._entries[self._places[id]]
            assert isinstance(step, Step) and step.id == StepId(id)
            self._entries[self._places[id]] = step.ended(output_of(result), failed)


def _blocks(record: Raw) -> list[Raw]:
    return mappings(mapping(record.get("message")).get("content"))
