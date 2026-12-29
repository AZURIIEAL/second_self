"""How close is each thread to your mind right now?

Heat is the chance that you come back to a thread soon. It is learned from how you
have come back to things before, so there is no fixed number of days anywhere:

* Time is counted in your own activity. A week away from the keyboard is no time at all.
* "Soon" means within one of your typical working days, measured from your history.
* How much silence, size, unfinished work and repeated returns matter is fitted to you.
"""

import math
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from statistics import median

from .history import EDITED
from .threads import Thread

ACTIVE, RECENT, ARCHIVE = "active", "recent", "archive"

# Layers are chances of coming back within a working day, not ages.
LIKELY = 0.25
UNLIKELY = 0.03

# What to believe before there is history: silence cools, everything else keeps warm.
#         always  silence  size  unfinished  returns
PRIOR = [0.5, -1.0, 0.3, 0.4, 0.4]


@dataclass
class Rhythm:
    """One person's way of leaving work and coming back to it."""

    weights: list[float]
    day: int  # turns in a typical working day
    examples: int = 0


def loose_ends(thread: Thread, until: int | None = None) -> bool:
    """Was it left with failing tests, or with changes that were never committed?"""
    loose = False
    for turn, tick in zip(thread.turns, thread.ticks):
        if until is not None and tick > until:
            break
        if any(w >= EDITED for w in turn.files.values()):
            loose = True
        if turn.commits or turn.merged:
            loose = False
        if turn.tests_failing:
            loose = True
    return loose


def signs(thread: Thread, now: int) -> list[float]:
    """What could be known about the thread at that moment, and nothing later."""
    count = bisect_right(thread.ticks, now)
    ticks = thread.ticks[:count]
    returns = sum(b - a > 1 for a, b in zip(ticks, ticks[1:]))
    return [1.0, math.log1p(now - ticks[-1]), math.log1p(count), float(loose_ends(thread, now)), math.log1p(returns)]


def chance(weights: list[float], x: list[float]) -> float:
    z = sum(w * v for w, v in zip(weights, x))
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))


def typical_day(times: list[float]) -> int:
    per_day = Counter(datetime.fromtimestamp(t).date() for t in times)
    return max(5, round(median(per_day.values()))) if per_day else 20


def examples(threads: list[Thread], first: int, last: int, day: int, step: int = 1) -> list[tuple[list[float], bool]]:
    """Every past moment is a question with a known answer: did you come back soon?"""
    rows = []
    for now in range(first, last - day + 1, step):
        for thread in threads:
            if thread.ticks[0] > now:
                continue
            after = bisect_right(thread.ticks, now)
            if thread.ticks[after - 1] == now:
                continue  # it is what you are doing at that moment
            came_back = after < len(thread.ticks) and thread.ticks[after] <= now + day
            rows.append((signs(thread, now), came_back))
    return rows


def learn(threads: list[Thread], ticks: int, times: list[float]) -> Rhythm:
    day = typical_day(times)
    rows = examples(threads, 1, ticks, day, step=max(1, ticks // 150))
    return Rhythm(_logistic(rows, PRIOR), day, len(rows))


def _logistic(rows: list[tuple[list[float], bool]], prior: list[float], trust: float = 20.0) -> list[float]:
    """Logistic regression by Newton's method, held near the prior until there is evidence."""
    w, n = list(prior), len(prior)
    for _ in range(12):
        slope = [-trust * (w[i] - prior[i]) for i in range(n)]
        curve = [[trust if i == j else 0.0 for j in range(n)] for i in range(n)]
        for x, y in rows:
            p = chance(w, x)
            for i in range(n):
                slope[i] += (y - p) * x[i]
                for j in range(n):
                    curve[i][j] += p * (1 - p) * x[i] * x[j]
        step = _solve(curve, slope)
        w = [a + b for a, b in zip(w, step)]
        if max(map(abs, step)) < 1e-5:
            break
    return w


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[pivot] = m[pivot], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def heat(thread: Thread, now: int, rhythm: Rhythm) -> float:
    return 1.0 if thread.ticks[-1] == now else chance(rhythm.weights, signs(thread, now))


def layer(thread: Thread, now: int, rhythm: Rhythm, pinned: bool = False, done_at: float | None = None) -> str:
    if pinned or thread.ticks[-1] == now:
        return ACTIVE
    if done_at is not None and thread.turns[-1].at <= done_at:
        return ARCHIVE  # you said it is finished, and have not touched it since
    warmth = heat(thread, now, rhythm)
    return ACTIVE if warmth >= LIKELY else RECENT if warmth >= UNLIKELY else ARCHIVE


def by_project(threads: list[Thread]) -> list[Thread]:
    """Each project as one long thread.

    You rarely return to one exact task, but often to the project it was part of. A
    project can still be close when every single task in it has faded.
    """
    whole: dict[str, Thread] = {}
    for thread in threads:
        project = whole.setdefault(thread.project, Thread(thread.project, thread.project))
        project.turns += thread.turns
        project.ticks += thread.ticks
    for project in whole.values():
        order = sorted(range(len(project.ticks)), key=project.ticks.__getitem__)
        project.turns = [project.turns[i] for i in order]
        project.ticks = [project.ticks[i] for i in order]
    return list(whole.values())


@dataclass
class Movement:
    """What your attention has been doing over the last working day."""

    current: Thread
    juggling: list[Thread]  # threads you keep switching between
    detour_from: Thread | None  # the main work, if this looks like a short side trip
    drifting: list[Thread]  # was close a working day ago, and is slipping away


def movement(threads: list[Thread], now: int, rhythm: Rhythm) -> Movement:
    start = now - rhythm.day
    current = max(threads, key=lambda t: t.ticks[-1])

    def visits(thread: Thread) -> int:
        lately = [t for t in thread.ticks if t > start]
        return sum(b - a > 1 for a, b in zip(lately, lately[1:])) + bool(lately)

    juggling = [t for t in threads if visits(t) >= 2]
    # A detour is short so far, and leaves something substantial directly before it.
    left = next((t for t in threads if t is not current and current.ticks[0] - 1 in t.ticks[-1:]), None)
    detour = left if left and len(current.ticks) <= 2 and len(left.ticks) >= 5 else None
    drifting = [
        t for t in threads
        if t is not current and t is not detour and t.ticks[0] <= start and t.ticks[-1] <= start
        and chance(rhythm.weights, signs(t, start)) >= LIKELY > heat(t, now, rhythm)
    ]  # fmt: skip
    return Movement(current, juggling if len(juggling) > 1 else [], detour, drifting)


def ranking(scores: list[float], came_back: list[bool]) -> float:
    """How often a thread you returned to was ranked above one you did not (0.5 is guessing)."""
    yes = [s for s, y in zip(scores, came_back) if y]
    no = sorted(s for s, y in zip(scores, came_back) if not y)
    if not yes or not no:
        return float("nan")
    wins = sum((bisect_left(no, s) + bisect_right(no, s)) / 2 for s in yes)
    return wins / (len(yes) * len(no))
