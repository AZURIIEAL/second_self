from typing import Protocol


class AccessRepository(Protocol):
    """Keeps which projects are locked."""

    def lock(self, project: str, at: float) -> None: ...

    def unlock(self, project: str) -> None: ...

    def locked(self) -> set[str]: ...
