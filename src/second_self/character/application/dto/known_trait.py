from dataclasses import dataclass

from second_self.character.application.dto.said import Said


@dataclass(frozen=True, slots=True)
class KnownTrait:
    """Something about the developer, how sure it is, and why it is believed."""

    id: str
    statement: str
    standing: str
    confirmed: bool
    occasions: int
    evidence: tuple[Said, ...]
