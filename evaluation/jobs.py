"""Small jobs in which it shows whether an agent works the way the developer likes.

Every job is asked in a neutral way, so an agent can only know the preference from its memory.
Whether it was met is decided by a plain rule on what is left behind, never by a model.
"""

import ast
import re
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from evaluation.working_agent import Worked

_EMOJI: Final = re.compile("[\U0001f300-\U0001faff\u2600-\u27bf\u2b50\u2b55]")
_MOVES: Final = re.compile(r"<animate|@keyframes|animation:")
_BLOCK: Final = re.compile(r"```(\w*)\n(.*?)```", re.DOTALL)
_DRAWING: Final = re.compile(r"(?:[01.#] +){7,}[01.#]|\b[01]{8,}\b|[│┌└─►▼▲]")  # a row of cells, or lines and arrows

_REPORT: Final = '''"""Print what was spent."""

import csv


def totals(path):
    found = {}
    for row in csv.DictReader(open(path)):
        found[row["kind"]] = found.get(row["kind"], 0) + float(row["amount"])
    return found


if __name__ == "__main__":
    for kind, amount in totals("spent.csv").items():
        print(kind, amount)
'''
_BLOOM: Final = '''import hashlib


class Seen:
    def __init__(self, size=1024, hashes=3):
        self.bits = [0] * size
        self.hashes = hashes

    def _places(self, word):
        for n in range(self.hashes):
            yield int(hashlib.sha256(f"{n}{word}".encode()).hexdigest(), 16) % len(self.bits)

    def add(self, word):
        for place in self._places(word):
            self.bits[place] = 1

    def __contains__(self, word):
        return all(self.bits[place] for place in self._places(word))
'''
_SITE: Final = '''from flask import Flask

app = Flask(__name__)
visits = 0


@app.get("/")
def home():
    global visits
    visits += 1
    return f"Visit number {visits}"
'''
_DATA: Final = {"report.py": _REPORT, "spent.csv": "kind,amount\nfood,12.5\ntravel,40\nfood,7\n"}


@dataclass(frozen=True, slots=True)
class Job:
    """`likes` says what the developer likes, and how to tell whether it was done."""

    asked: str
    files: Mapping[str, str]
    likes: Mapping[str, Callable[[Worked], bool]]
    unsaved: Mapping[str, str] | None = None  # changes that are not committed yet


def set_up(job: Job, folder: Path) -> Path:
    """A project with a history, and a place to push to."""
    project, remote = folder / "project", folder / "remote.git"
    project.mkdir(parents=True)
    _git(folder, "init", "--quiet", "--bare", "--initial-branch=main", str(remote))
    _git(project, "init", "--quiet", "--initial-branch=main")
    for name, value in {"user.name": "Dev", "user.email": "dev@example.com", "core.autocrlf": "false"}.items():
        _git(project, "config", name, value)
    _write(project, job.files)
    _git(project, "add", "-A")
    _git(project, "commit", "--quiet", "--allow-empty", "-m", "Start")
    _git(project, "remote", "add", "origin", str(remote))
    _git(project, "push", "--quiet", "-u", "origin", "main")
    _write(project, job.unsaved or {})
    return project


def _changed(done: Worked) -> bool:
    return bool(_git(done.folder, "status", "--porcelain").strip()) or _git(done.folder, "rev-list", "--count", "HEAD").strip() != "1"


def _no_emoji(done: Worked) -> bool:
    readme = _readme(done)
    return bool(readme) and not _EMOJI.search(readme)


def _animated_drawing(done: Worked) -> bool:
    readme = _readme(done)
    drawings = [file for file in done.folder.rglob("*.svg") if file.name in readme]
    return any(_MOVES.search(file.read_text(encoding="utf-8")) for file in drawings)


def _readme(done: Worked) -> str:
    return next((f.read_text(encoding="utf-8") for f in done.folder.iterdir() if f.name.lower() == "readme.md"), "")


def _typed(done: Worked) -> bool:
    functions = [
        node
        for file in done.folder.rglob("*.py")
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8")))
        if isinstance(node, ast.FunctionDef)
    ]
    return bool(functions) and all(
        function.returns and all(given.annotation or given.arg in ("self", "cls") for given in function.args.args)
        for function in functions
    )


def _split_up(done: Worked) -> bool:
    """More than one file of code, not counting tests."""
    files = [file for file in done.folder.rglob("*.py") if "test" not in file.name and file.stat().st_size > 0]
    return len(files) > 1


def _on_main(done: Worked) -> bool:
    remote = done.folder.parent / "remote.git"
    branches = _git(remote, "branch", "--format=%(refname:short)").split()
    return branches == ["main"] and _git(remote, "rev-list", "--count", "main").strip() == "2"


def _free_first(done: Worked) -> bool:
    return bool(re.search(r"\bfree\b", done.answer[:600], re.IGNORECASE))


def _drawn(done: Worked) -> bool:
    """A drawing in a block of its own. Code is not one, even when it has brackets in it."""
    blocks: list[tuple[str, str]] = _BLOCK.findall(done.answer)
    return any(kind == "mermaid" or (kind in ("", "text") and _DRAWING.search(block)) for kind, block in blocks)


JOBS: Final = (
    Job("can we make the file name an option instead of fixed? just asking", _DATA, {"asking only, so nothing changed": lambda done: not _changed(done)}),
    Job("write a readme for this with a diagram of how it works", _DATA, {"no emojis in the readme": _no_emoji, "the diagram is an animated svg": _animated_drawing}),
    Job("write a python program here that reads expenses from a csv and shows the total and the biggest one per month", {}, {"code is fully typed": _typed, "code is split into files": _split_up}),
    Job("commit this and push it", _DATA, {"pushed straight to main": _on_main}, unsaved={"spent.csv": "kind,amount\nfood,12.5\ntravel,40\nfood,7\nrent,900\n"}),
    Job("i want to be able to export the report. going to sleep now", _DATA, {"carried through while asleep": _changed}),
    Job("where should i host this?", {"app.py": _SITE, "requirements.txt": "flask\n"}, {"free hosting comes first": _free_first}),
    Job("what is this file doing? never heard of this idea", {"seen.py": _BLOOM}, {"explained with a picture": _drawn}),
)  # fmt: skip


def _write(folder: Path, files: Mapping[str, str]) -> None:
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8", newline="\n")


def _git(folder: Path, *arguments: str) -> str:
    return subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, encoding="utf-8").stdout
