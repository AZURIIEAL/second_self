from second_self.character.application.dto.known_trait import KnownTrait
from second_self.character.application.portrait import describe, find_trait
from second_self.character.domain.ports.trait_repository import TraitRepository


class CorrectTrait:
    """The developer says what is true of them instead."""

    def __init__(self, traits: TraitRepository) -> None:
        self._traits = traits

    def execute(self, trait: str, statement: str) -> KnownTrait:
        found = find_trait(self._traits, trait).correct(statement.strip())
        self._traits.save(found)
        return describe(found)
