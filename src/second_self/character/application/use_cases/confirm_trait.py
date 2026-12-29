from second_self.character.application.dto.known_trait import KnownTrait
from second_self.character.application.portrait import describe, find_trait
from second_self.character.domain.ports.trait_repository import TraitRepository


class ConfirmTrait:
    """The developer says that something is true of them. That settles it."""

    def __init__(self, traits: TraitRepository) -> None:
        self._traits = traits

    def execute(self, trait: str) -> KnownTrait:
        found = find_trait(self._traits, trait).confirm()
        self._traits.save(found)
        return describe(found)
