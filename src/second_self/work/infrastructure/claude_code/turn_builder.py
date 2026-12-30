from datetime import datetime

from second_self.work.domain.models.choice import Choice
from second_self.work.domain.models.ids import SessionId, TurnId
from second_self.work.domain.models.involvement import EDITED, MENTIONED, OPENED
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.paths import normalise_path
from second_self.work.infrastructure.claude_code import shell_command
from second_self.work.infrastructure.claude_code.models.record import Record
from second_self.work.infrastructure.claude_code.models.text_block import TextBlock
from second_self.work.infrastructure.claude_code.models.tool_call import ToolCall
from second_self.work.infrastructure.claude_code.models.tool_result import ToolResult
from second_self.work.infrastructure.claude_code.project_finder import ProjectFinder
from second_self.work.infrastructure.claude_code.prompt_cleaner import opened_files
from second_self.work.infrastructure.redaction import redact

_NOISE_FOLDERS = {
    "node_modules", "site-packages", ".git", ".venv", "venv", "__pycache__", "dist", "build", ".next", ".claude", ".agents",
}  # fmt: skip
_EDITORS = {"Edit", "Write", "NotebookEdit"}
_THIS_MEMORY = "mcp__second-self__"  # how Claude Code names the tools of this memory
_LOADING = "ToolSearch"  # only makes another tool ready
_OUTCOME = 6000  # characters
_CLOSING = 1500  # of those, for the end, where an agent asks how to go on


class TurnBuilder:
    """A turn that is still collecting what happened after the prompt."""

    def __init__(self, prompt: Record, text: str, session: SessionId, folder: str) -> None:
        self.session = session
        self._prompt = prompt
        self._text = redact(text)
        self._folder = folder  # where the session was started
        self._files: dict[str, float] = {}
        self._changed: dict[str, None] = {}  # used as a set that keeps its order
        self._commits = 0
        self._merged = False
        self._tests: set[str] = set()
        self._tests_failing: bool | None = None
        self._said: list[str] = []
        self._tools: set[str] = set()
        self._choices: list[Choice] = []
        self._until = prompt.timestamp
        for path in opened_files(prompt.text):
            self._touch(path, MENTIONED)

    def follow(self, record: Record) -> None:
        self._until = record.timestamp or self._until
        self._choices += [Choice(redact(c.question), c.options, redact(c.picked)) for c in record.choices]
        for block in record.blocks:
            match block:
                case TextBlock() if record.kind == "assistant":
                    self._said.append(block.text)
                case ToolCall():
                    self._follow_call(block, normalise_path(record.folder))
                case ToolResult() if block.call_id in self._tests:
                    self._tests_failing = block.failed

    def build(self, projects: ProjectFinder, title: str) -> Turn:
        return Turn(
            id=TurnId(self._prompt.id),
            session=self.session,
            at=self.at,
            project=projects.project_of(self._folder, self._files),
            branch=self._prompt.branch,
            text=self._text,
            files=self._files,
            changed=tuple(self._changed),
            commits=self._commits,
            merged=self._merged,
            tests_failing=self._tests_failing,
            reply=self._gist(),
            title=redact(title),
            outcome=_ends(redact(self._said[-1])) if self._said else "",
            choices=tuple(self._choices),
            only_memory=self._asked_only_memory(),
            until=_seconds(self._until),
        )

    @property
    def at(self) -> float:
        return _seconds(self._prompt.timestamp)

    def _follow_call(self, call: ToolCall, folder: str) -> None:
        self._tools.add(call.name)
        if call.name in _EDITORS:
            self._touch(normalise_path(call.path), EDITED)
            self._change(normalise_path(call.path))
        elif call.name == "Read":
            self._touch(normalise_path(call.path), OPENED)
        if call.command is None:
            return
        for path in shell_command.files_named(call.command, folder):
            self._touch(path, MENTIONED)
        for path in shell_command.files_written(call.command, folder):
            self._change(path)
        self._commits += shell_command.commits(call.command)
        self._merged |= shell_command.merges(call.command)
        if shell_command.runs_tests(call.command):
            self._tests.add(call.id)

    def _touch(self, path: str, involvement: float) -> None:
        if _is_project_file(path):
            self._files[path] = max(involvement, self._files.get(path, 0.0))

    def _change(self, path: str) -> None:
        if _is_project_file(path) and not path.startswith("/tmp/"):
            self._changed.pop(path, None)  # the latest change comes last
            self._changed[path] = None

    def _asked_only_memory(self) -> bool:
        used = self._tools - {_LOADING}
        return bool(used) and all(name.startswith(_THIS_MEMORY) for name in used)

    def _gist(self) -> str:
        """The first and last thing the agent said, which name the task and its result."""
        ends = self._said[:1] + self._said[-1:] if len(self._said) > 1 else self._said
        return "\n".join(redact(part)[:700] for part in ends)  # cut last, or half a key could stay


def _seconds(timestamp: str | None) -> float:
    return datetime.fromisoformat((timestamp or "").replace("Z", "+00:00")).timestamp()


def _ends(text: str) -> str:
    """A long report without its middle."""
    return text if len(text) <= _OUTCOME else f"{text[: _OUTCOME - _CLOSING]}\n…\n{text[-_CLOSING:]}"


def _is_project_file(path: str) -> bool:
    return bool(path) and not _NOISE_FOLDERS.intersection(path.split("/")) and "/appdata/local/temp/" not in path
