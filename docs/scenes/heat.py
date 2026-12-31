"""How a piece of work moves away from your mind, and comes back."""

import math
from collections.abc import Sequence
from typing import Final

from docs.drawing.diagram import Diagram
from docs.drawing.palette import BACKDROP, BLUE, FRAME, GREEN, MUTED, ORANGE, TEXT, Color
from docs.drawing.shapes import box, label
from docs.invented.history import SHOP, turn
from second_self.work.domain.models.activity import Activity
from second_self.work.domain.models.rhythm import Rhythm
from second_self.work.domain.services.heat import LIKELY, UNLIKELY, heat
from second_self.work.domain.services.rhythm_learner import PRIOR

_MESSAGES: Final = 8  # that the work took
_ALL: Final = 160  # messages about something else
_HOLIDAY: Final = 50
_RECALL: Final = 122
_LEFT, _RIGHT, _TOP, _BOTTOM = 76, 676, 62, 332
_LOWEST: Final = 0.01


def heat_curve() -> Diagram:
    picture = Diagram(880, 420, 13, "Work fades while you do other things, slower when it is unfinished, and not at all on a holiday")
    saved, failing = _work(False, recalled=True), _work(True, recalled=False)
    picture.behind(_line(failing, ORANGE), _line(saved, BLUE))
    _uncover(picture)

    for chance, words in ((1.0, "100%"), (LIKELY, f"{LIKELY:.0%}"), (UNLIKELY, f"{UNLIKELY:.0%}"), (_LOWEST, "1%")):
        y = _y(chance)
        picture.add(f'<path d="M{_LEFT} {y:g}H{_RIGHT}" stroke="{FRAME}"/>')
        picture.text(_LEFT - 10, y + 4.5, words, 12.5, anchor="end")
    picture.text(_LEFT - 48, 38, "The chance that you come back to it within a working day", 13, anchor="start")
    for messages in range(0, _ALL + 1, 40):
        picture.text(_x(messages), _BOTTOM + 20, str(messages), 12.5)
    picture.text((_LEFT + _RIGHT) / 2, _BOTTOM + 41, "messages about other work since then", 13)
    for top, bottom, name, told in (
        (1.0, LIKELY, "Active", "told in detail"), (LIKELY, UNLIKELY, "Recent", "told in one line"), (UNLIKELY, _LOWEST, "Archive", "found by searching"),
    ):  # fmt: skip
        middle = (_y(top) + _y(bottom)) / 2
        picture.text(_RIGHT + 22, middle - 3, name, 15, TEXT, "start", 600)
        picture.text(_RIGHT + 22, middle + 16, told, 13, anchor="start")

    holiday, recall = _x(_HOLIDAY), _x(_RECALL)
    dashes = f'stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="6 4"'
    picture.keep(4.0, f'<path d="M{holiday:g} {_TOP}V{_BOTTOM}" {dashes}/>' + label(holiday + 10, _TOP + 22, "two weeks off:", 13, TEXT, "start")
                 + label(holiday + 10, _TOP + 40, "nothing fades", 13, TEXT, "start"))  # fmt: skip
    back = _y(heat(saved, _MESSAGES + _RECALL, _rhythm()))
    picture.keep(8.6, f'<circle cx="{recall:g}" cy="{back:g}" r="5" fill="{GREEN}" stroke="{BACKDROP}" stroke-width="2"/>'
                 + label(recall - 12, back + 4, "you ask about it again", 13, TEXT, "end"))  # fmt: skip
    picture.legend((BLUE, "Work that was committed"), (ORANGE, "The same work, but a test still fails"), (GREEN, "Looked up again"))
    return picture


def _uncover(picture: Diagram) -> None:
    """The lines are there from the start, under a cover that moves away: that keeps both at the same message."""
    wide = _RIGHT - _LEFT
    stops = ((0.0, 0.0), (0.4, 0.0), (3.6, _HOLIDAY), (5.0, _HOLIDAY), (8.5, _RECALL), (8.9, _RECALL), (10.6, _ALL), (13.0, _ALL))
    moving = picture.time.animate([(at, f"transform:translateX({wide * messages / _ALL:g}px)") for at, messages in stops])
    picture.define(f'<clipPath id="plot">{box(_LEFT, _TOP - 8, wide + 4, _BOTTOM - _TOP + 12, 0, "")}</clipPath>')
    cover = box(_LEFT, _TOP - 8, wide + 4, _BOTTOM - _TOP + 12, 0, f'fill="{BACKDROP}"')
    edge = f'<path d="M{_LEFT} {_TOP}V{_BOTTOM}" stroke="{TEXT}" stroke-opacity=".5" stroke-width="1.5"/>'
    picture.add(f'<g clip-path="url(#plot)"><g class="{moving}" transform="translate({wide + 6} 0)">{cover}{edge}</g></g>')


def _work(fails: bool, recalled: bool) -> Activity:
    turns = [turn(f"m{n}", "s", n * 60, SHOP, "", "", failing=fails if n == _MESSAGES else None) for n in range(1, _MESSAGES + 1)]
    return Activity(turns=turns, ticks=list(range(1, _MESSAGES + 1)), revisits=[_MESSAGES + _RECALL] if recalled else [])


def _rhythm() -> Rhythm:
    """What it believes about everybody, before it has learned how one person comes back to things."""
    return Rhythm(PRIOR, 20)


def _line(work: Activity, color: Color) -> str:
    points: Sequence[tuple[float, float]] = [(_x(n), _y(heat(work, _MESSAGES + n, _rhythm()))) for n in range(_ALL + 1)]
    path = "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    return f'<path d="M{path}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>'


def _x(messages: float) -> float:
    return _LEFT + (_RIGHT - _LEFT) * messages / _ALL


def _y(chance: float) -> float:
    """Each step down is as many times less likely as the one before."""
    return _TOP + (_BOTTOM - _TOP) * math.log(chance) / math.log(_LOWEST)
