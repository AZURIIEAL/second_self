"""Learn how one person comes back to things, so that no number of days is fixed anywhere."""

from bisect import bisect_right
from collections import Counter
from collections.abc import Iterable, Sequence
from datetime import datetime
from statistics import median
from typing import Final

from second_self.work.domain.models.activity import Activity
from second_self.work.domain.models.rhythm import Rhythm
from second_self.work.domain.services.heat import signs
from second_self.work.domain.services.regression import Example, fit_chance

# What to believe before there is history: silence cools, everything else keeps warm.
#                                  always  silence  size  unfinished  returns
PRIOR: Final[tuple[float, ...]] = (0.5, -1.0, 0.3, 0.4, 0.4)


def learn_rhythm(activities: Sequence[Activity], now: int, times: Iterable[float]) -> Rhythm:
    day = _typical_day(times)
    examples = _examples(activities, now, day, step=max(1, now // 150))
    return Rhythm(fit_chance(examples, PRIOR), day, len(examples))


def _typical_day(times: Iterable[float]) -> int:
    per_day = Counter(datetime.fromtimestamp(time).date() for time in times)
    return max(5, round(median(per_day.values()))) if per_day else 20


def _examples(activities: Sequence[Activity], last: int, day: int, step: int) -> list[Example]:
    """Every past moment is a question with a known answer: did you come back soon?"""
    examples: list[Example] = []
    attention = [activity.attention for activity in activities]
    for now in range(1, last - day + 1, step):
        for activity, ticks in zip(activities, attention):
            if ticks[0] > now:
                continue
            after = bisect_right(ticks, now)
            if ticks[after - 1] == now:
                continue  # it is what you are doing at that moment
            came_back = after < len(ticks) and ticks[after] <= now + day
            examples.append((signs(activity, now), came_back))
    return examples
