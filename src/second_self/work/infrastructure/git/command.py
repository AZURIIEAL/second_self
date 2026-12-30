"""Ask git something, without ever changing the project."""

import os
import subprocess
import sys
from pathlib import Path
from typing import Final

_LONGEST: Final = 10  # seconds
# A project can name a program of its own to watch its files. That is not to be started from here.
_SAFELY: Final = ("--no-optional-locks", "-c", "core.fsmonitor=false")


def ask_git(folder: Path, *question: str) -> str | None:
    """None when git is missing, slow, or does not want to answer."""
    window = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        done = subprocess.run(
            ["git", *_SAFELY, "-C", str(folder), *question],
            stdin=subprocess.DEVNULL,  # an agent may be talking to this program there
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=_LONGEST,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1"},  # nothing is to be fetched
            creationflags=window,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def repository_of(folder: Path) -> Path | None:
    """The folder that git keeps, which may be further up."""
    return next((place for place in (folder, *folder.parents) if (place / ".git").exists()), None)
