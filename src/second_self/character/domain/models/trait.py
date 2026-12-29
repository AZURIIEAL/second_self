from dataclasses import dataclass, replace
from typing import Final, Self

from second_self.character.domain.models.evidence import Evidence
from second_self.character.domain.models.standing import Standing

_OCCASIONS: Final = 3  # one remark made in a hurry is not a trait


@dataclass(frozen=True, slots=True)
class Trait:
    """Something that is true of the developer in all their work, such as a taste or a way of deciding."""

    id: str
    statement: str
    evidence: tuple[Evidence, ...] = ()
    confirmed: bool = False
    rejected: bool = False

    @property
    def occasions(self) -> int:
        """Saying it five times in one session is still one occasion."""
        return len({evidence.session for evidence in self.evidence})

    @property
    def standing(self) -> Standing:
        if self.rejected:
            return Standing.REJECTED
        return Standing.EARNED if self.confirmed or self.occasions >= _OCCASIONS else Standing.NOTICED

    def shown_by(self, evidence: Evidence) -> Self:
        if any(known.message == evidence.message for known in self.evidence):
            return self
        return replace(self, evidence=(*self.evidence, evidence))

    def confirm(self) -> Self:
        return replace(self, confirmed=True, rejected=False)

    def correct(self, statement: str) -> Self:
        """In the developer's own words, so there is nothing left to prove."""
        return replace(self, statement=statement, confirmed=True, rejected=False)

    def reject(self) -> Self:
        """What it was based on is let go. Only the statement stays, so that it is not learned again."""
        return replace(self, evidence=(), confirmed=False, rejected=True)
