import re
import tarfile
import tempfile
from collections.abc import Collection
from pathlib import Path
from typing import Final

from second_self.work.domain.models.version import Version
from second_self.work.domain.ports.committed_code import CommittedCode
from second_self.work.domain.services.paths import is_within, normalise_path
from second_self.work.domain.services.secret_files import is_secret_file
from second_self.work.infrastructure.git.command import ask_git, repository_of

# Git knows more ways to name a commit, such as one that was thrown away. Only branches are meant here.
_BRANCH: Final = re.compile(r"(?!.*(?:\.\.|//))\w[\w./+#-]{0,200}")
_LARGEST: Final = 1_000_000  # bytes of one file: what is larger is not written by hand
_IN_ALL: Final = 200_000_000


class GitCommittedCode(CommittedCode):
    def current(self, project: str) -> Version | None:
        folder = Path(project)
        if not folder.is_dir() or repository_of(folder) is None:
            return None
        name = (ask_git(folder, "branch", "--show-current") or "").strip()
        return _version(project, name or "no branch", "HEAD")

    def on_branch(self, project: str, branch: str) -> Version | None:
        folder = Path(project)
        if not _BRANCH.fullmatch(branch) or not folder.is_dir() or repository_of(folder) is None:
            return None
        here = _version(project, branch, f"refs/heads/{branch}")
        return here or _version(project, branch, f"refs/remotes/origin/{branch}")

    def copy(self, version: Version, into: str, without: Collection[str]) -> bool:
        with tempfile.TemporaryDirectory() as beside:
            packed = Path(beside, "code.tar")
            asked = ("archive", "--format=tar", f"--output={packed}", version.commit)
            if ask_git(Path(version.project), *asked) is None:
                return False
            _unpack(packed, Path(into), version.project, without)
        return True


def _version(project: str, branch: str, name: str) -> Version | None:
    commit = ask_git(Path(project), "rev-parse", "--verify", "--quiet", "--end-of-options", f"{name}^{{commit}}")
    return Version(project, branch, commit.strip()) if commit else None


def _unpack(packed: Path, into: Path, project: str, without: Collection[str]) -> None:
    """Plain files only: a link could lead out of the copy."""
    room = _IN_ALL
    with tarfile.open(packed) as files:
        for file in files:
            place = into / file.name
            original = normalise_path(f"{project}/{file.name}")
            if (
                not file.isfile()
                or file.size > min(_LARGEST, room)
                or is_secret_file(file.name)
                or any(is_within(original, folder) for folder in without)
                or not place.resolve().is_relative_to(into.resolve())
            ):
                continue
            content = files.extractfile(file)
            if content is None:
                continue
            try:
                place.parent.mkdir(parents=True, exist_ok=True)
                place.write_bytes(content.read())
            except OSError:  # a name that this system does not allow
                continue
            room -= file.size
