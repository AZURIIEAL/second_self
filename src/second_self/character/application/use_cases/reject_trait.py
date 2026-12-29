from second_self.character.application.dto.known_trait import KnownTrait
from second_self.character.application.portrait import describe, find_trait
from second_self.character.domain.ports.trait_repository import TraitRepository


class RejectTrait:
    """The developer says that something is not true of them. It is not learned again."""

    def __init__(self, traits: TraitRepository) -> None:
        self._traits = traits

    def execute(self, trait: str) -> KnownTrait:
        found = find_trait(self._traits, trait).reject()
        self._traits.save(found)
        return describe(found)
