from second_self.character.application.dto.known_trait import KnownTrait
from second_self.character.application.portrait import describe
from second_self.character.domain.models.standing import Standing
from second_self.character.domain.ports.trait_repository import TraitRepository


class KnowDeveloper:
    """What is known about the developer. This never fades, whatever they work on."""

    def __init__(self, traits: TraitRepository) -> None:
        self._traits = traits

    def execute(self, only_earned: bool = True) -> list[KnownTrait]:
        """Without `only_earned`, also what was noticed but is not sure yet. Never what was rejected."""
        wanted = {Standing.EARNED} if only_earned else {Standing.EARNED, Standing.NOTICED}
        found = [trait for trait in self._traits.all() if trait.standing in wanted]
        surest_first = sorted(found, key=lambda t: (t.standing != Standing.EARNED, not t.confirmed, -t.occasions))
        return [describe(trait) for trait in surest_first]
