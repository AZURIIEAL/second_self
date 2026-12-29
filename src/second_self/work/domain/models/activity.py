from dataclasses import dataclass, field

from second_self.work.domain.models.turn import Turn


@dataclass(kw_only=True)
class Activity:
    """Turns in the order they happened, each with its tick: its place in everything you did."""

    turns: list[Turn] = field(default_factory=list)
    ticks: list[int] = field(default_factory=list)
    revisits: list[int] = field(default_factory=list)  # ticks at which it was brought back to mind

    @property
    def last_tick(self) -> int:
        return self.ticks[-1]

    @property
    def attention(self) -> list[int]:
        """Every tick at which it was on your mind, whether you worked on it or only looked back."""
        return sorted({*self.ticks, *self.revisits}) if self.revisits else self.ticks

    @property
    def is_work(self) -> bool:
        return any(turn.is_work for turn in self.turns)

    def has_loose_ends(self, until: int | None = None) -> bool:
        """Was it left with failing tests, or with changes that were never committed?"""
        loose = False
        for turn, tick in zip(self.turns, self.ticks):
            if until is not None and tick > until:
                break
            if turn.changed:
                loose = True
            if turn.saved:
                loose = False
            if turn.tests_failing:
                loose = True
        return loose
