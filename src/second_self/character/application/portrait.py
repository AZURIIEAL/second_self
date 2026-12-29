from second_self.character.application.dto.known_trait import KnownTrait
from second_self.character.application.dto.said import Said
from second_self.character.application.errors import CharacterError
from second_self.character.domain.models.trait import Trait
from second_self.character.domain.ports.trait_repository import TraitRepository


def describe(trait: Trait) -> KnownTrait:
    said = tuple(Said(evidence.at, evidence.quote) for evidence in trait.evidence)
    return KnownTrait(trait.id, trait.statement, trait.standing.value, trait.confirmed, trait.occasions, said)


def find_trait(traits: TraitRepository, start: str) -> Trait:
    """The one trait whose id starts like this."""
    found = [trait for trait in traits.all() if start and trait.id.startswith(start.lower())]
    if len(found) != 1:
        raise CharacterError(f"{'More than one trait' if found else 'No trait'} starts with '{start}'.")
    return found[0]
