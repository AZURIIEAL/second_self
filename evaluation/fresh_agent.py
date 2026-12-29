"""A Claude that knows nothing: no tools, no memory, no settings, and nothing it hears is kept."""

import json
import os
import shutil
import subprocess
import tempfile
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MODEL = os.environ.get("EVALUATION_MODEL", "sonnet")
AT_ONCE = 10
_ALONE = ("--no-session-persistence", "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "", "--tools", "")
_ROLE = "You answer exactly in the form that is asked for, with nothing before or after it."


def ask_all(prompts: Sequence[str]) -> list[str]:
    with ThreadPoolExecutor(AT_ONCE) as pool:
        return list(pool.map(_ask, prompts))


def json_part(answer: str) -> str:
    """The list or object in an answer, without the words or fence that a model may put around it."""
    starts = [at for at in (answer.find("["), answer.find("{")) if at >= 0]
    end = max(answer.rfind("]"), answer.rfind("}"))
    if not starts or end < min(starts):
        raise ValueError(f"No JSON in: {answer[:200]}")
    part = answer[min(starts) : end + 1]
    json.loads(part)
    return part


def _ask(prompt: str) -> str:
    command = [_claude(), "--print", "--model", MODEL, "--system-prompt", _ROLE, *_ALONE]
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(command, input=prompt, capture_output=True, encoding="utf-8", cwd=empty, timeout=300)
    if done.returncode:
        raise RuntimeError(f"Claude could not answer: {(done.stderr or done.stdout)[:300]}")
    return done.stdout


def _claude() -> str:
    """From the path, or the one inside the VS Code extension."""
    extensions = (Path.home() / ".vscode/extensions").glob("anthropic.claude-code-*/resources/native-binary/claude*")
    newest = sorted(extensions, key=lambda file: file.stat().st_mtime)
    found = shutil.which("claude") or (str(newest[-1]) if newest else None)
    if found is None:
        raise RuntimeError("Claude Code is needed for this, and was not found.")
    return found
