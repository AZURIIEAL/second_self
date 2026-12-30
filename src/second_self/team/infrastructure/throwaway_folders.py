import os
import shutil
import stat
import tempfile
from collections.abc import Callable

from second_self.team.domain.ports.scratch import Scratch


class ThrowawayFolders(Scratch):
    def make(self) -> str:
        # The long name of the folder: on Windows this can be a short one, which is another path to who compares them.
        return os.path.realpath(tempfile.mkdtemp(prefix="second-self-answer-"))

    def clear(self, folder: str) -> None:
        shutil.rmtree(folder, onexc=_try_harder)


def _try_harder(remove: Callable[[str], object], path: str, error: BaseException) -> None:
    """A file that may only be read cannot be removed on Windows, and one that is still open has to stay."""
    try:
        os.chmod(path, stat.S_IWRITE)
        remove(path)
    except OSError:
        return
