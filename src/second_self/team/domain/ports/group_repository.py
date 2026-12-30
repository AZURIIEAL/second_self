from typing import Protocol

from second_self.team.domain.models.group import Group


class GroupRepository(Protocol):
    """Keeps the group this developer is in. There is one at most."""

    def load(self) -> Group | None: ...

    def save(self, group: Group) -> None: ...

    def clear(self) -> None: ...
