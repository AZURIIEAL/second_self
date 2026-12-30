import os
from pathlib import Path

from second_self.conversation.domain.ports.folders import Folders


class FoldersOnDisk(Folders):
    def find(self, path: str) -> str | None:
        if not Path(path).is_absolute() or not Path(path).is_dir():
            return None
        return os.path.realpath(path)
