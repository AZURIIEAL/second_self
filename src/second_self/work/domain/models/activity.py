from collections.abc import Iterator
from dataclasses import dataclass, field

from second_self.work.domain.models.turn import Turn


@dataclass(kw_only=True)
class Activity:
    """Turns in the order they happened, each with its tick: its place in everything you did."""

    turns: list[Turn] = field(default_factory=list)
    ticks: list[int] = field(default_factory=list)
    revisits: list[int] = field(default_factory=list)  # ticks at which it was brought back to mind
    saves: dict[int, float] = field(default_factory=dict)  # tick -> time at which its project had nothing to commit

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
        return self.is_failing(until) or self.is_uncommitted(until)

    def is_uncommitted(self, until: int | None = None) -> bool:
        uncommitted = False
        for turn in self._turns_until(until):
            if turn.changed:
                uncommitted = not self._was_saved_after(turn, until)
            if turn.saved:
                uncommitted = False
        return uncommitted

    def is_failing(self, until: int | None = None) -> bool:
        """Did the tests fail the last time they ran, without anything being committed after?"""
        failing = False
        for turn in self._turns_until(until):
            if turn.saved:
                failing = False
            if turn.tests_failing is not None:
                failing = turn.tests_failing
        return failing

    def _turns_until(self, until: int | None) -> Iterator[Turn]:
        for turn, tick in zip(self.turns, self.ticks):
            if until is not None and tick > until:
                break
            yield turn

    def _was_saved_after(self, turn: Turn, until: int | None) -> bool:
        return any(at >= turn.ended for tick, at in self.saves.items() if until is None or tick <= until)
