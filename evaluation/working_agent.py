"""A fresh Claude that does a small job in a throwaway project, with or without Second Self."""

import json
import os
import subprocess
from collections.abc import Sequence
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from evaluation.fresh_agent import MODEL, claude
from second_self.bootstrap import database_file
from second_self.work.infrastructure.sqlite.database import connect

_LONGEST = 240  # seconds
_TOOLS = ("Read", "Write", "Edit", "Glob", "Grep", "Bash(git *)", "Bash(ls *)", "Bash(mkdir *)", "mcp__second-self")
_HERE = Path(__file__).resolve().parent.parent


@dataclass(frozen=True, slots=True)
class Worked:
    """What came of a job. The files are still in the folder."""

    folder: Path
    answer: str
    looked: bool  # it asked Second Self about the developer


def work(folder: Path, asked: str, memory: Path | None) -> Worked:
    """`memory` is the folder with the memory to connect to, or None to work without one."""
    servers = {"second-self": _server(memory)} if memory else {}
    command = [claude(), "--print", "--model", MODEL, "--output-format", "stream-json", "--verbose"]
    command += ["--no-session-persistence", "--setting-sources", "", "--strict-mcp-config"]
    command += ["--mcp-config", json.dumps({"mcpServers": servers}), "--permission-mode", "acceptEdits"]
    command += ["--allowed-tools", ",".join(_TOOLS)]
    done = subprocess.run(command, input=asked, capture_output=True, encoding="utf-8", cwd=folder, timeout=_LONGEST)
    if done.returncode:
        raise RuntimeError(f"Claude could not work: {(done.stderr or done.stdout)[-300:]}")
    answer = ""
    for line in done.stdout.splitlines():
        record: dict[str, object] = json.loads(line)
        if record.get("type") == "result":
            answer = str(record.get("result") or "")
    asked_memory = any(f'"name":"mcp__second-self__{tool}"' in done.stdout for tool in ("current_work", "about_developer"))
    return Worked(folder, answer, asked_memory)


def memory_without(projects: Sequence[str], folder: Path) -> Path:
    """A copy of the memory that never heard of these projects, since this test is discussed in them."""
    with closing(connect(database_file())) as real, closing(connect(folder / "second-self.db")) as copy:
        real.backup(copy)
        with copy:
            for project in projects:
                copy.execute("DELETE FROM turns WHERE project LIKE ?", (f"%/{project}%",))
    return folder


def _server(memory: Path) -> dict[str, object]:
    program = _HERE / ".venv" / ("Scripts/second-self.exe" if os.name == "nt" else "bin/second-self")
    nothing_new = memory / "no-history"
    nothing_new.mkdir(exist_ok=True)
    arguments = ["--source", str(nothing_new), "mcp"]
    return {"command": str(program), "args": arguments, "env": {"SECOND_SELF_HOME": str(memory)}}
