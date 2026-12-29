"""How close is a piece of work to your mind right now?

Heat is the chance that you come back to it within one of your typical working days.
Time is counted in your own activity, so a week away from the keyboard is no time at all.
"""

import math
from bisect import bisect_right
from typing import Final

from second_self.work.domain.models.activity import Activity
from second_self.work.domain.models.layer import Layer
from second_self.work.domain.models.mark import Mark
from second_self.work.domain.models.rhythm import Rhythm
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.services.regression import chance

# Layers are chances of coming back within a working day, not ages.
LIKELY: Final = 0.25
UNLIKELY: Final = 0.03


def signs(activity: Activity, now: int) -> tuple[float, ...]:
    """What could be known at that moment, and nothing later.

    In order: always, silence, size, unfinished, returns.
    """
    count = bisect_right(activity.ticks, now)
    ticks = [tick for tick in activity.attention if tick <= now]
    returns = sum(b - a > 1 for a, b in zip(ticks, ticks[1:]))
    unfinished = float(activity.has_loose_ends(now))
    return (1.0, math.log1p(now - ticks[-1]), math.log1p(count), unfinished, math.log1p(returns))


def heat(activity: Activity, now: int, rhythm: Rhythm) -> float:
    return 1.0 if activity.last_tick == now else chance(rhythm.weights, signs(activity, now))


def layer_of(thread: Thread, now: int, rhythm: Rhythm, mark: Mark) -> Layer:
    if mark.pinned or thread.last_tick == now:
        return Layer.ACTIVE
    if mark.done_at is not None and thread.turns[-1].at <= mark.done_at:
        return Layer.ARCHIVE  # you said it is finished, and have not touched it since
    warmth = heat(thread, now, rhythm)
    return Layer.ACTIVE if warmth >= LIKELY else Layer.RECENT if warmth >= UNLIKELY else Layer.ARCHIVE
