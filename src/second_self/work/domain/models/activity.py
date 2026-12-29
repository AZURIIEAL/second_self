from dataclasses import dataclass, field

from second_self.work.domain.models.turn import Turn


@dataclass(kw_only=True)
class Activity:
    """Turns in the order they happened, each with its tick: its place in everything you did."""

    turns: list[Turn] = field(default_factory=list)
    ticks: list[int] = field(default_factory=list)

    @property
    def last_tick(self) -> int:
        return self.ticks[-1]

    def has_loose_ends(self, until: int | None = None) -> bool:
        """Was it left with failing tests, or with changes that were never committed?"""
        loose = False
        for turn, tick in zip(self.turns, self.ticks):
            if until is not None and tick > until:
                break
            if turn.edited:
                loose = True
            if turn.saved:
                loose = False
            if turn.tests_failing:
                loose = True
        return loose
