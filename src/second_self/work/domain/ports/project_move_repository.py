from typing import Protocol


class ProjectMoveRepository(Protocol):
    """Keeps which project folders were renamed or moved."""

    def save(self, old: str, new: str) -> None: ...

    def all(self) -> dict[str, str]:
        """Old folder -> new folder."""
        ...
