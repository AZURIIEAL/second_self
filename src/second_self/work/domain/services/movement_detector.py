"""Notice when you switch, juggle, take a detour or drift away."""

from collections.abc import Sequence

from second_self.work.domain.models.movement import Movement
from second_self.work.domain.models.rhythm import Rhythm
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.services.heat import LIKELY, heat, signs
from second_self.work.domain.services.regression import chance


def detect_movement(threads: Sequence[Thread], now: int, rhythm: Rhythm) -> Movement:
    start = now - rhythm.day
    current = max(threads, key=lambda thread: thread.last_tick)
    juggling = tuple(thread for thread in threads if _visits(thread, start) >= 2)
    detour = _detour(threads, current)
    drifting = tuple(
        thread
        for thread in threads
        if thread is not current
        and thread is not detour
        and thread.last_tick <= start
        and chance(rhythm.weights, signs(thread, start)) >= LIKELY > heat(thread, now, rhythm)
    )
    return Movement(current, juggling if len(juggling) > 1 else (), detour, drifting)


def _visits(thread: Thread, start: int) -> int:
    lately = [tick for tick in thread.ticks if tick > start]
    return sum(b - a > 1 for a, b in zip(lately, lately[1:])) + bool(lately)


def _detour(threads: Sequence[Thread], current: Thread) -> Thread | None:
    """A detour is short so far, and leaves something substantial directly before it."""
    left = next((t for t in threads if t is not current and t.last_tick == current.ticks[0] - 1), None)
    return left if left and len(current.ticks) <= 2 and len(left.ticks) >= 5 else None
