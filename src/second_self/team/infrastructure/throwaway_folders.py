import os
import shutil
import stat
import tempfile
import time
from collections.abc import Callable
from contextlib import suppress
from pathlib import Path, PurePath
from typing import Final

from second_self.team.domain.ports.scratch import Scratch


_NAMED: Final = "second-self-answer-"
_OLD: Final = 3600.0  # seconds: no answer takes this long


def is_throwaway(folder: str) -> bool:
    return PurePath(folder.replace("\\", "/")).name.startswith(_NAMED)


class ThrowawayFolders(Scratch):
    def __init__(self, clock: Callable[[], float] = time.time) -> None:
        self._clock = clock

    def make(self) -> str:
        # The long name of the folder: on Windows this can be a short one, which is another path to who compares them.
        return os.path.realpath(tempfile.mkdtemp(prefix=_NAMED))

    def clear(self, folder: str) -> None:
        shutil.rmtree(folder, onexc=_try_harder)

    def sweep(self) -> None:
        for left in Path(tempfile.gettempdir()).glob(f"{_NAMED}*"):
            with suppress(OSError):
                if self._clock() - left.stat().st_mtime > _OLD:
                    self.clear(str(left))


def _try_harder(remove: Callable[[str], object], path: str, error: BaseException) -> None:
    """A file that may only be read cannot be removed on Windows, and one that is still open has to stay."""
    try:
        os.chmod(path, stat.S_IWRITE)
        remove(path)
    except OSError:
        return
