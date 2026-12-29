from typing import Protocol

from second_self.work.domain.models.revisit import Revisit


class RevisitRepository(Protocol):
    """Keeps when past work was brought back to mind."""

    def save(self, revisit: Revisit) -> None: ...

    def all(self) -> list[Revisit]: ...
