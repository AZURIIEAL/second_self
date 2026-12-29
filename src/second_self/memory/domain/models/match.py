from dataclasses import dataclass

from second_self.memory.domain.models.memory import Memory


@dataclass(frozen=True, slots=True)
class Match:
    """A memory that answers a question, and how well."""

    memory: Memory
    score: float
    covers: float  # the share of the question it speaks to, 0 to 1
