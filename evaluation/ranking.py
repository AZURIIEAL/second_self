from bisect import bisect_left, bisect_right
from collections.abc import Sequence


def ranking(heats: Sequence[float], came_back: Sequence[bool]) -> float:
    """How often work you returned to was warmer than work you did not (0.5 is guessing)."""
    yes = [heat for heat, returned in zip(heats, came_back) if returned]
    no = sorted(heat for heat, returned in zip(heats, came_back) if not returned)
    if not yes or not no:
        return float("nan")
    wins = sum((bisect_left(no, heat) + bisect_right(no, heat)) / 2 for heat in yes)
    return wins / (len(yes) * len(no))
