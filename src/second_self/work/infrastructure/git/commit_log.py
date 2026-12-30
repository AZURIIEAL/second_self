from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Final

from second_self.work.domain.models.commit import Commit
from second_self.work.domain.ports.commit_log import CommitLog
from second_self.work.infrastructure.git.command import ask_git, repository_of
from second_self.work.infrastructure.redaction import redact


_AT_ONCE: Final = 8


class GitCommitLog(CommitLog):
    def since(self, moments: Mapping[str, float]) -> dict[str, list[Commit]]:
        with ThreadPoolExecutor(_AT_ONCE) as pool:
            return dict(zip(moments, pool.map(_commits, moments.keys(), moments.values())))


def _commits(project: str, moment: float) -> list[Commit]:
    folder = Path(project)
    if not folder.is_dir() or repository_of(folder) is None:
        return []
    me = (ask_git(folder, "config", "user.email") or "").strip().lower()
    log = ask_git(folder, "log", "--all", f"--since={int(moment)}", "--format=%at%x09%ae%x09%s", "--", ".")
    return [commit for line in (log or "").splitlines() if (commit := _commit(line, me))]


def _commit(line: str, me: str) -> Commit | None:
    at, _, rest = line.partition("\t")
    author, _, subject = rest.partition("\t")
    return Commit(float(at), redact(subject)) if me and author.lower() == me else None
