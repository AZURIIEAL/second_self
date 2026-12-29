"""Read Claude Code history into turns.

A turn is one thing the developer asked for, together with what happened because of
it: the files that were read or changed, the commits, the state the tests were left in.
Automated messages (task notifications, summaries, resumes) are not turns, since
Mnemosyne learns only from what the developer said and did.
"""

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Iterable, Iterator

from second_self.work.infrastructure.redaction import redact

EDITED = 1.0
OPENED = 0.35
MENTIONED = 0.2

_WRAPPERS = re.compile(
    r"<(ide_opened_file|ide_selection|ide_diagnostics|system-reminder|local-command-\w+|command-message)\b[^>]*>.*?</\1>",
    re.S,
)
_COMMAND = re.compile(r"<command-name>\s*/?([^<]*?)\s*</command-name>", re.S)
_COMMAND_ARGS = re.compile(r"<command-args>(.*?)</command-args>", re.S)
_OPENED_FILE = re.compile(r"<ide_opened_file>The user opened the file (.+?) in the IDE", re.S)
_PASTE = re.compile(r"<pasted_content\b[^>]*>(.*?)</pasted_content[^>]*>", re.S)
_INTERRUPTED = re.compile(r"^\s*\[Request interrupted by user[^\]]*\]\s*$")
_PATH = re.compile(r"""(?:[A-Za-z]:[\\/]|\.{0,2}/)?[\w.@()\-]+(?:[\\/][\w.@()\-]+)*\.[A-Za-z][A-Za-z0-9]{0,5}\b""")
_SHELL = r"""(?<![.\w-])(?:sh|bash|zsh|pwsh|powershell)\b(?:[^|;&\n"']|"[^"\n]*"|'[^'\n]*')*?"""
_HEREDOC = re.compile(
    rf"(?P<shell>{_SHELL})?(?P<start>(?<!<)<<(?!<)-?\s*(?P<q>['\"]?)(?P<end>\w+)(?P=q)[^\n]*)\n(?P<body>.*?)(?:^\s*(?P=end)\s*?$|\Z)",
    re.S | re.M,
)
_HERE_STRING = re.compile(r"@(['\"])\r?\n.*?\n\1@", re.S)  # PowerShell
_QUOTED = re.compile(rf"""(?P<shell>{_SHELL}\s-(?:\w*c|Command)\s+)?(?P<text>"(?:\\.|[^"\\])*"|'[^']*')""", re.S)
_GIT = r"\bgit(?:\s+-[Cc]\s+\S+|\s+-\S+)*\s+"  # with options such as -C <folder>
_COMMIT = re.compile(_GIT + r"commit\b(?!-)")
_MERGE = re.compile(_GIT + r"merge\b(?!-)|\bgh\s+pr\s+merge\b")
_TEST = re.compile(
    r"\b(pytest|unittest|vitest|jest|playwright test|(?:npm|pnpm|yarn)\s+(?:run\s+)?test|go\s+test|cargo\s+test|dotnet\s+test)\b"
)
_NOISE_DIRS = {
    "node_modules", "site-packages", ".git", ".venv", "venv", "__pycache__", "dist", "build", ".next", ".claude", ".agents",
}  # fmt: skip
_CODE_LIKE = {
    "py", "js", "ts", "tsx", "jsx", "mjs", "cjs", "go", "rs", "java", "cs", "cpp", "c", "h", "html", "css", "scss",
    "json", "yaml", "yml", "toml", "md", "txt", "sql", "sh", "ps1", "ipynb", "svg", "png", "jpg", "pdf", "tex", "env",
    "csv", "onnx", "pt", "proto", "vue", "svelte", "xml", "ini", "cfg", "lock", "docx",
}  # fmt: skip


@dataclass
class Turn:
    id: str
    session: str
    at: float
    project: str
    branch: str
    text: str
    files: dict[str, float] = field(default_factory=dict)
    commits: int = 0
    merged: bool = False
    tests_failing: bool | None = None  # None: no tests were run
    reply: str = ""  # how the agent described the work; used to tell topics apart, never to learn about you
    title: str = ""  # the session's title, on its first turn only


def norm(path: str) -> str:
    path = path.strip().strip("\"'").replace("\\", "/")
    return re.sub(r"^/([a-zA-Z])/", r"\1:/", path).rstrip("/").lower()


def _useful(path: str) -> bool:
    parts = path.split("/")
    return not _NOISE_DIRS.intersection(parts) and "/appdata/local/temp/" not in path


def _within(path: str, root: str) -> bool:
    return path == root or path.startswith(root + "/")


def _content(record: dict) -> list[dict]:
    content = (record.get("message") or {}).get("content")
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b for b in content or [] if isinstance(b, dict)]


def _kind(value) -> str | None:
    return value.get("kind") if isinstance(value, dict) else value


def is_prompt(record: dict) -> bool:
    if record.get("type") != "user" or any(record.get(k) for k in ("isMeta", "isSidechain", "isCompactSummary")):
        return False
    if any(b.get("type") == "tool_result" for b in _content(record)):
        return False
    # Older versions wrote no origin. Newer ones say who sent the message.
    origin = _kind(record.get("origin"))
    if "turnOrigin" in record or "origin" in record:
        return origin == "human"
    return "promptSource" in record


def clean_prompt(raw: str) -> tuple[str, list[str]]:
    """Return what the developer typed, and the files the editor said were open."""
    opened = [norm(p) for p in _OPENED_FILE.findall(raw)]
    command = _COMMAND.search(raw)
    args = _COMMAND_ARGS.search(raw)
    text = _WRAPPERS.sub(" ", raw)
    text = _PASTE.sub(lambda m: " " + m[1][:600] + " ", text)
    if command:
        text = f"/{command[1]} {args[1] if args else ''}"
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return ("" if _INTERRUPTED.match(text) else text), opened


def _ran(command: str) -> str:
    """Only what was run: no file contents, messages or search terms.

    Text handed to a shell (sh -c "...") is kept, because that text is run.
    """

    def heredoc(m: re.Match) -> str:
        return f"{m['shell']}{m['start']}\n{m['body']}" if m["shell"] else m["start"]

    def quoted(m: re.Match) -> str:
        if not m["shell"]:
            return '""'
        script = m["text"][1:-1].replace('\\"', '"')
        return f"{m['shell']}\n{_ran(script)}\n"

    return _QUOTED.sub(quoted, _HERE_STRING.sub('""', _HEREDOC.sub(heredoc, command)))


def committed(command: str) -> bool:
    return bool(_COMMIT.search(_ran(command)))


def _paths_in_command(command: str, cwd: str) -> Iterator[str]:
    # Heredoc bodies are file contents, not places the command worked on.
    command = re.split(r"<<-?\s*['\"]?\w+", command, maxsplit=1)[0]
    for match in _PATH.findall(command):
        if match.rsplit(".", 1)[-1].lower() not in _CODE_LIKE:
            continue
        path = norm(match)
        if not re.match(r"^[a-z]:/|^/", path):
            path = f"{cwd}/{path.removeprefix('./')}"
        if "../" not in path:
            yield path


class _Open:
    """A turn that is still collecting what happened after the prompt."""

    def __init__(self, record: dict, text: str, opened: list[str]):
        self.record, self.text = record, text
        self.files: dict[str, float] = {}
        self.commits, self.merged, self.failing = 0, False, None
        self.tests: set[str] = set()
        self.said: list[str] = []
        for path in opened:
            self.touch(path, MENTIONED)

    def touch(self, path: str, weight: float) -> None:
        if path and _useful(path):
            self.files[path] = max(weight, self.files.get(path, 0))

    def follow(self, record: dict) -> None:
        cwd = norm(record.get("cwd") or "")
        for block in _content(record):
            if block.get("type") == "text" and record["type"] == "assistant":
                self.said.append(block.get("text", ""))
            elif block.get("type") == "tool_use":
                args = block.get("input") or {}
                target = norm(str(args.get("file_path") or args.get("notebook_path") or ""))
                if block.get("name") in ("Edit", "Write", "NotebookEdit"):
                    self.touch(target, EDITED)
                elif block.get("name") == "Read":
                    self.touch(target, OPENED)
                command = args.get("command")
                if isinstance(command, str):
                    for path in _paths_in_command(command, cwd):
                        self.touch(path, MENTIONED)
                    self.commits += committed(command)
                    self.merged |= bool(_MERGE.search(_ran(command)))
                    if _TEST.search(command):
                        self.tests.add(block.get("id"))
            elif block.get("type") == "tool_result" and block.get("tool_use_id") in self.tests:
                self.failing = bool(block.get("is_error"))


def _gist(said: list[str]) -> str:
    """The first and last thing the agent said, which name the task and its result."""
    ends = said[:1] + said[-1:] if len(said) > 1 else said
    return redact("\n".join(part[:700] for part in ends))


def _timestamp(record: dict) -> float:
    return datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00")).timestamp()


def _project(cwd: str, files: dict[str, float], roots: list[str]) -> str:
    """The project that was worked on, which is not always the folder that was open."""

    def root_of(path: str) -> str | None:
        return next((r for r in roots if _within(path, r)), None)

    home = root_of(cwd) or cwd
    votes: Counter[str] = Counter()
    for path, weight in files.items():
        votes[root_of(path) or home] += weight
    if votes:
        best, weight = votes.most_common(1)[0]
        # Only strong evidence moves a turn out of the folder it was typed in.
        if best != home and weight >= 2 * votes[home] and weight >= EDITED:
            return best
    return home


def _roots(starts: Iterable[str]) -> list[str]:
    """Known project folders, most specific first.

    A folder that only holds other projects (d:/projects) is opened to its children.
    """
    found = {s for s in starts if s}
    for start in list(found):
        base = Path(start)
        try:
            if base.is_dir() and not (base / ".git").exists():
                found |= {norm(str(c)) for c in base.iterdir() if c.is_dir() and (c / ".git").exists()}
        except OSError:
            pass
    return sorted(found, key=len, reverse=True)


def read_turns(folder: Path) -> list[Turn]:
    opens: list[tuple[str, str, _Open]] = []
    starts: set[str] = set()
    seen: set[str] = set()
    titles: dict[str, str] = {}
    for path in sorted(folder.glob("*/*.jsonl")):
        current: _Open | None = None
        start = ""
        with path.open(encoding="utf-8", errors="replace") as lines:
            for line in lines:
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(record, dict) and record.get("type") == "ai-title":
                    titles[path.stem] = str(record.get("aiTitle") or "")
                if not isinstance(record, dict) or record.get("isSidechain") or "timestamp" not in record:
                    continue
                if not start and record.get("cwd"):
                    start = norm(record["cwd"])
                    starts.add(start)
                if is_prompt(record):
                    if record["uuid"] in seen:  # a resumed session repeats its past
                        current = None
                        continue
                    seen.add(record["uuid"])
                    raw = "\n".join(b.get("text", "") for b in _content(record) if b.get("type") == "text")
                    text, opened = clean_prompt(raw)
                    if text:
                        current = _Open(record, redact(text), opened)
                        opens.append((path.stem, start, current))
                elif current and record.get("type") in ("user", "assistant"):
                    current.follow(record)
    roots = _roots(starts)
    turns = [
        Turn(
            id=o.record["uuid"],
            session=session,
            at=_timestamp(o.record),
            project=_project(start, o.files, roots),
            branch=o.record.get("gitBranch") or "",
            text=o.text,
            files=o.files,
            commits=o.commits,
            merged=o.merged,
            tests_failing=o.failing,
            reply=_gist(o.said),
        )
        for session, start, o in opens
    ]
    turns.sort(key=lambda t: t.at)
    for turn in turns:
        turn.title = redact(titles.pop(turn.session, ""))
    return turns
