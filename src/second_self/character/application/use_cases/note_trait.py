import hashlib

from second_self.character.application.dto.known_trait import KnownTrait
from second_self.character.application.errors import CharacterError
from second_self.character.application.portrait import describe, find_trait
from second_self.character.domain.models.evidence import Evidence
from second_self.character.domain.models.trait import Trait
from second_self.character.domain.ports.trait_repository import TraitRepository
from second_self.character.domain.services.wording import same_words
from second_self.work.application.use_cases.find_said import FindSaid
from second_self.work.application.use_cases.sync_history import SyncHistory

_TELLING = 3  # words: "yes" can be quoted for anything


class NoteTrait:
    """An agent noticed something about the developer, and has to show where they said it.

    Mnemosyne learns only from what the developer said. An agent's own idea of them, without
    their words to show for it, is refused.
    """

    def __init__(self, sync: SyncHistory, said: FindSaid, traits: TraitRepository) -> None:
        self._sync = sync
        self._said = said
        self._traits = traits

    def execute(self, statement: str, quote: str, known: str | None = None) -> KnownTrait:
        """`known` is the id of a trait that this is more evidence for."""
        if len(same_words(quote).split()) < _TELLING:
            raise CharacterError(f"The quote is too short to show anything. Use at least {_TELLING} words.")
        self._sync.execute()
        message = self._said.execute(quote)
        if message is None:
            raise CharacterError("The developer never said that. Quote them exactly, typing mistakes included.")
        trait = find_trait(self._traits, known) if known else self._same_or_new(statement)
        if trait.rejected:
            raise CharacterError(f"The developer said this is not true of them: {trait.statement}")
        trait = trait.shown_by(Evidence(message.id, message.session, message.at, quote.strip()))
        self._traits.save(trait)
        return describe(trait)

    def _same_or_new(self, statement: str) -> Trait:
        words = same_words(statement)
        if not words:
            raise CharacterError("Say what is true of the developer.")
        same = next((trait for trait in self._traits.all() if same_words(trait.statement) == words), None)
        return same or Trait(id=hashlib.sha256(words.encode()).hexdigest()[:12], statement=statement.strip())
