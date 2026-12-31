"""Pieces of a drawing that stand still."""

import math
from collections.abc import Sequence
from html import escape
from typing import Final, TypeAlias

from docs.drawing.palette import MUTED, Color

Point: TypeAlias = tuple[float, float]

_LETTER: Final = 0.5  # how wide a usual letter is, compared with the size of the text


def label(
    x: float,
    y: float,
    words: str,
    size: float = 14,
    color: Color = MUTED,
    anchor: str = "middle",
    weight: int = 400,
    spacing: str = "",
) -> str:
    spread = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{color}" font-weight="{weight}" '
        f'text-anchor="{anchor}"{spread}>{escape(words, quote=False)}</text>'
    )


def width_of(words: str, size: float) -> float:
    """About how wide a text is. No font is asked, so leave some room."""
    return len(words) * size * _LETTER


def wrap(words: str, width: int) -> list[str]:
    """Lines of at most `width` letters."""
    lines = [""]
    for word in words.split():
        if lines[-1] and len(lines[-1]) + 1 + len(word) > width:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def wrap_evenly(words: str, width: int) -> list[str]:
    """As few lines as possible, and about as long as each other, so that no word stands alone."""
    count = len(wrap(words, width))
    narrowest = next(shorter for shorter in range(1, width + 1) if len(wrap(words, shorter)) == count)
    return wrap(words, narrowest)


def box(x: float, y: float, width: float, height: float, radius: float, look: str) -> str:
    return f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" rx="{radius:g}" {look}/>'


def chip(x: float, y: float, words: str, color: Color) -> str:
    """A small rounded tag that starts at x, with y in its middle."""
    width = width_of(words, 13) + 24
    look = f'fill="{color}" fill-opacity=".13" stroke="{color}" stroke-opacity=".6"'
    return box(x, y - 14, width, 28, 14, look) + label(x + width / 2, y + 5, words, 13, color, weight=600)


def rounded_path(points: Sequence[Point], radius: float = 10) -> tuple[str, float]:
    """A path through the points with rounded corners, and how long it is."""
    path, length, at = f"M{points[0][0]:g} {points[0][1]:g}", 0.0, points[0]
    for before, corner, after in zip(points, points[1:], points[2:]):
        there, on = math.dist(before, corner), math.dist(corner, after)
        bend = min(radius, there / 2, on / 2)
        enter = _towards(corner, before, bend / there)
        leave = _towards(corner, after, bend / on)
        length += math.dist(at, enter) + 1.62 * bend
        path += f"L{enter[0]:g} {enter[1]:g}Q{corner[0]:g} {corner[1]:g} {leave[0]:g} {leave[1]:g}"
        at = leave
    return path + f"L{points[-1][0]:g} {points[-1][1]:g}", length + math.dist(at, points[-1])


def _towards(start: Point, end: Point, share: float) -> Point:
    return start[0] + (end[0] - start[0]) * share, start[1] + (end[1] - start[1]) * share
