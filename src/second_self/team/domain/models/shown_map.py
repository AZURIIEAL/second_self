from dataclasses import dataclass

from second_self.team.domain.models.shown_file import ShownFile
from second_self.team.domain.models.shown_tie import ShownTie
from second_self.team.domain.models.shown_work import ShownWork


@dataclass(frozen=True, slots=True)
class ShownMap:
    """All work somebody else shows, and how it hangs together."""

    mark: str  # another map has another mark
    works: tuple[ShownWork, ...]
    ties: tuple[ShownTie, ...]
    files: tuple[ShownFile, ...]
