from typing import Protocol

from second_self.work.domain.models.save_point import SavePoint


class SavePointRepository(Protocol):
    """Keeps the moments at which everything was committed."""

    def save(self, point: SavePoint) -> None: ...

    def all(self) -> list[SavePoint]: ...
