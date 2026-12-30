from typing import Protocol


class Folders(Protocol):
    def find(self, path: str) -> str | None:
        """The folder as the disk spells it, or nothing when it does not exist."""
        ...
