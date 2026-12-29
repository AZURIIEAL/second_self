from dataclasses import dataclass

from second_self.character.application.use_cases.confirm_trait import ConfirmTrait
from second_self.character.application.use_cases.correct_trait import CorrectTrait
from second_self.character.application.use_cases.know_developer import KnowDeveloper
from second_self.character.application.use_cases.note_trait import NoteTrait
from second_self.character.application.use_cases.reject_trait import RejectTrait


@dataclass(frozen=True, slots=True)
class CharacterActions:
    """Everything that can be asked or said about the developer."""

    know: KnowDeveloper
    note: NoteTrait
    confirm: ConfirmTrait
    correct: CorrectTrait
    reject: RejectTrait
