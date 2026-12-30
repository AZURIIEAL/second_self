from dataclasses import dataclass

from second_self.team.application.dto.acquaintance import Acquaintance


@dataclass(frozen=True, slots=True)
class Admission:
    """What somebody gets who joins."""

    group: str
    host: Acquaintance
    others: tuple[Acquaintance, ...]
