from second_self.character.domain.models.trait import Trait
from second_self.character.domain.ports.trait_repository import TraitRepository


class MemoryTraits(TraitRepository):
    def __init__(self) -> None:
        self._traits: dict[str, Trait] = {}

    def save(self, trait: Trait) -> None:
        self._traits[trait.id] = trait

    def all(self) -> list[Trait]:
        return list(self._traits.values())
