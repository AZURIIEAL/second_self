from typing import Protocol


class Scratch(Protocol):
    """Folders to throw away."""

    def make(self) -> str: ...

    def clear(self, folder: str) -> None: ...

    def sweep(self) -> None:
        """Clear what a program left that ended in the middle."""
        ...
