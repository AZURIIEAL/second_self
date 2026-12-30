"""Find the Claude Code sessions that are open, and what each is doing.

Claude Code keeps a small file about every open session and deletes it at the end. That
file is its own business and can change with any version, so what cannot be read is
left out instead of guessed.
"""

import json
import time
from collections.abc import Callable, Iterator
from pathlib import Path, PurePosixPath

from second_self.work.domain.models.ids import SessionId
from second_self.work.domain.models.running_agent import RunningAgent
from second_self.work.domain.ports.agent_watcher import AgentWatcher
from second_self.work.domain.services.paths import normalise_path
from second_self.work.infrastructure.claude_code.models.record import Record
from second_self.work.infrastructure.claude_code.models.text_block import TextBlock
from second_self.work.infrastructure.claude_code.models.tool_call import ToolCall
from second_self.work.infrastructure.claude_code.process import is_running
from second_self.work.infrastructure.claude_code.record_parser import parse_record
from second_self.work.infrastructure.redaction import redact

_END = 400_000  # letters: enough of the end of a session to find its latest step
_QUIET = 120  # seconds without news before a helper counts as finished
_ASKS = "AskUserQuestion"


class ClaudeCodeAgents(AgentWatcher):
    def __init__(
        self,
        sessions: Path,
        history: Path,
        clock: Callable[[], float] = time.time,
        alive: Callable[[int], bool] = is_running,
        ignore: Callable[[str], bool] = lambda folder: False,
    ) -> None:
        """`ignore` knows the folders of agents that are shown in another way."""
        self._sessions = sessions
        self._history = history
        self._clock = clock
        self._alive = alive
        self._ignore = ignore

    def running(self) -> list[RunningAgent]:
        return [agent for file in sorted(self._sessions.glob("*.json")) if (agent := self._agent(file))]

    def _agent(self, file: Path) -> RunningAgent | None:
        try:
            found: object = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None  # it was closed or being written at this moment
        if not isinstance(found, dict):
            return None
        pid, session, folder = found.get("pid"), found.get("sessionId"), found.get("cwd")
        since = found.get("statusUpdatedAt") or found.get("startedAt")
        if not (isinstance(pid, int) and isinstance(session, str) and isinstance(folder, str)):
            return None
        if not isinstance(since, int) or self._ignore(folder) or not self._alive(pid):
            return None
        log = next(self._history.glob(f"*/{session}.jsonl"), None)
        step = _latest_step(log) if log else None
        asks = isinstance(step, ToolCall) and step.name == _ASKS
        busy = found.get("status") == "busy"
        return RunningAgent(
            session=SessionId(session),
            folder=folder,
            working=busy and not asks,
            since=since / 1000,
            doing=redact(_in_words(step)) if busy else "",
            helpers=tuple(self._helpers(log.with_suffix(""))) if busy and log else (),
        )

    def _helpers(self, session: Path) -> Iterator[str]:
        for about in sorted(session.glob("subagents/*.meta.json")):
            log = about.with_name(about.name.replace(".meta.json", ".jsonl"))
            try:
                if self._clock() - log.stat().st_mtime > _QUIET:
                    continue
                found: object = json.loads(about.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(found, dict):
                yield redact(str(found.get("description") or found.get("agentType") or "Helping"))


def _latest_step(log: Path) -> ToolCall | TextBlock | None:
    """The last thing the agent did since it was asked something, if it did anything yet."""
    for record in _backwards(log):
        if record.is_prompt:
            return None
        if record.kind == "assistant" and not record.is_side_task:
            for block in reversed(record.blocks):
                if isinstance(block, ToolCall | TextBlock):
                    return block
    return None


def _backwards(log: Path) -> Iterator[Record]:
    try:
        with log.open("rb") as file:
            file.seek(max(0, log.stat().st_size - _END))
            lines = file.read().decode("utf-8", errors="replace").splitlines()
    except OSError:
        return
    for line in reversed(lines):  # the first line may be cut in half, and is then not a record
        record = parse_record(line)
        if record:
            yield record


def _in_words(step: ToolCall | TextBlock | None) -> str:
    if step is None:
        return "Thinking"
    if isinstance(step, TextBlock):
        return "Writing to you"
    file = PurePosixPath(normalise_path(step.path)).name
    match step.name:
        case "Edit" | "Write" | "NotebookEdit":
            return f"Editing {file}"
        case "Read":
            return f"Reading {file}"
        case "Grep" | "Glob":
            return "Searching the files"
        case "Agent" | "Task":
            return f"Calling in a helper: {step.about}"
        case name if name == _ASKS:
            return "Asking you a question"
        case name:
            return step.about or f"Using {name.rsplit('__', 1)[-1].replace('_', ' ')}"
