"""Say in plain words what a tool of Claude Code does."""

import difflib
from collections.abc import Sequence
from pathlib import PureWindowsPath
from typing import Final

from second_self.conversation.domain.models.diff import Diff
from second_self.conversation.domain.models.ids import StepId
from second_self.conversation.domain.models.option import Option
from second_self.conversation.domain.models.question import Question
from second_self.conversation.domain.models.step import Step
from second_self.conversation.infrastructure.claude_code.raw import Raw, mapping, mappings, text

ASKS: Final = "AskUserQuestion"
PLANS: Final = "ExitPlanMode"
_LINES: Final = 400  # of a diff
_OUTPUT: Final = 6000  # letters
_WRITERS: Final = {"Edit": "Edit", "MultiEdit": "Edit", "Write": "Write", "NotebookEdit": "Edit"}


def step_of(call: Raw) -> Step:
    name, given = text(call.get("name")), mapping(call.get("input"))
    title, detail = describe(name, given)
    return Step(StepId(text(call.get("id"))), title, detail, diff_of(name, given))


def describe(name: str, given: Raw) -> tuple[str, str]:
    """A short title, and the whole command or path."""
    path = text(given.get("file_path") or given.get("notebook_path"))
    file = PureWindowsPath(path).name  # reads both kinds of slashes
    match name:
        case "Edit" | "MultiEdit" | "Write" | "NotebookEdit":
            return f"{_WRITERS[name]} {file}", path
        case "Read":
            return f"Read {file}", path
        case "Bash" | "PowerShell":
            return text(given.get("description")) or "Run a command", text(given.get("command"))
        case "Grep" | "Glob":
            return f"Search for {text(given.get('pattern'))}", text(given.get("path"))
        case "Agent" | "Task":
            return f"Helper: {text(given.get('description'))}", text(given.get("prompt"))
        case "WebFetch":
            return "Read a web page", text(given.get("url"))
        case "WebSearch":
            return "Search the web", text(given.get("query"))
        case "Skill":
            return f"Use the skill {text(given.get('skill'))}", text(given.get("args"))
        case "ToolSearch":
            return "Look for the right tool", text(given.get("query"))
        case "TodoWrite" | "TaskCreate" | "TaskUpdate":
            return "Keep track of what is left to do", ""
        case _ if name.startswith("mcp__"):
            server, _, tool = name.removeprefix("mcp__").partition("__")
            return f"Ask {server}: {tool.replace('_', ' ')}", _arguments(given)
        case _:
            return name or "Do something", _arguments(given)


def diff_of(name: str, given: Raw) -> Diff | None:
    if name not in _WRITERS:
        return None
    if name == "Edit" or name == "MultiEdit":
        edits = mappings(given.get("edits")) or [given]
        lines = [line for edit in edits for line in _changes(text(edit.get("old_string")), text(edit.get("new_string")))]
    else:
        lines = [f"+{line}" for line in text(given.get("content") or given.get("new_source")).splitlines()]
    added, removed = (sum(line.startswith(sign) for line in lines) for sign in "+-")
    if len(lines) > _LINES:
        lines = [*lines[:_LINES], f" … {len(lines) - _LINES} more lines"]
    return Diff(tuple(lines), added, removed)


def questions_of(given: Raw, answers: Raw) -> tuple[Question, ...]:
    return tuple(
        Question(
            text=text(asked.get("question")),
            options=tuple(Option(text(o.get("label")), text(o.get("description"))) for o in mappings(asked.get("options"))),
            several=asked.get("multiSelect") is True,
            picked=text(answers.get(text(asked.get("question")))),
        )
        for asked in mappings(given.get("questions"))
    )


def output_of(result: Raw) -> str:
    """What a tool gave back. The start and the end say the most, so the middle is cut first."""
    content = result.get("content")
    found = content if isinstance(content, str) else "\n".join(text(part.get("text")) for part in mappings(content))
    if len(found) > _OUTPUT:
        found = f"{found[: _OUTPUT // 2]}\n…\n{found[-_OUTPUT // 2 :]}"
    return found.strip()


def _changes(old: str, new: str) -> Sequence[str]:
    lines = difflib.unified_diff(old.splitlines(), new.splitlines(), n=3, lineterm="")
    # The first two lines name the files, and the '@@' lines count from the start of the piece, not of the file.
    return [" …" if line.startswith("@@") else line for line in list(lines)[2:]][1:]


def _arguments(given: Raw) -> str:
    return ", ".join(f"{name}: {value}" for name, value in given.items())[:_OUTPUT]
