from dataclasses import dataclass

from second_self.work.domain.models.ids import ThreadId


@dataclass(frozen=True, slots=True)
class Tie:
    """Two pieces of work that used the same files."""

    one: ThreadId
    other: ThreadId
    strength: float
    files: tuple[str, ...]  # the ones that say the most come first
