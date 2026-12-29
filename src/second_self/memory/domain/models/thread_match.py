from dataclasses import dataclass

from second_self.memory.domain.models.match import Match


@dataclass(frozen=True, slots=True)
class ThreadMatch:
    """A piece of work that answers a question, with its best memories first."""

    thread: str
    matches: tuple[Match, ...]

    @property
    def score(self) -> float:
        """Several good memories count for more than one, but each next one adds half as much."""
        return sum(match.score * 0.5**place for place, match in enumerate(self.matches[:3]))
