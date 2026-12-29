from typing import Protocol

from second_self.character.domain.models.trait import Trait


class TraitRepository(Protocol):
    """Keeps what is known about the developer, with the evidence for it."""

    def save(self, trait: Trait) -> None: ...

    def all(self) -> list[Trait]:
        """The oldest first."""
        ...
