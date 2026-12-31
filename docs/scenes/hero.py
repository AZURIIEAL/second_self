"""Two weeks of work, and a new agent that knows about it."""

from collections.abc import Sequence
from itertools import groupby
from typing import Final

from docs.drawing.diagram import Diagram
from docs.drawing.palette import BLUE, FRAME, GREEN, MUTED, ORANGE, TEXT, Color
from docs.drawing.shapes import box, chip, label, width_of, wrap, wrap_evenly
from docs.invented.agent import new_agent
from docs.invented.history import AFTER_A_BREAK, MONDAY, TUESDAY, WEDNESDAY, WHY_A_CODE, history
from docs.invented.mind import Mind

_EACH: Final = 3.4
_LEAD: Final = 0.3
_TOP: Final = 62
_BOTTOM: Final = 466
_DAYS: Final = (
    ("Monday, in the shop", MONDAY),
    ("Tuesday, in the shop", TUESDAY),
    ("Wednesday, in the blog", WEDNESDAY),
    ("Two weeks later, in the shop", AFTER_A_BREAK),
)


def hero() -> Diagram:
    starts = [_LEAD + _EACH * number for number in range(len(_DAYS))]
    session = _LEAD + _EACH * len(_DAYS) + 0.4
    agent = new_agent()
    picture = Diagram(880, 500, session + 8.6, "Work moves away as you go on to other things. A new agent knows what you are on, and finds the rest")
    picture.zone(20, 20, 500, 460, "What you and your agents say", ORANGE)
    picture.zone(540, 20, 320, 460, "What Mnemosyne makes of it", GREEN)

    talk = _Talk(picture)
    for (name, day), at in zip(_DAYS, starts):
        first = next(turn for turn in history(day) if turn.session == f"s{day}")
        talk.heading(name, at)
        talk.bubble(first.text, True, at + 0.1)
        talk.bubble(first.outcome, False, at + 1.0)
    talk.heading("A new session, with an agent that was never there", session)
    talk.bubble(WHY_A_CODE, True, session + 2.6)
    talk.bubble(agent.answer, False, session + 4.6)
    talk.finish()

    minds = [Mind.after(history(day)) for _, day in _DAYS]
    recalled = Mind.after(history(), minds[-1].ids[agent.found])
    _closeness(picture, [*zip([at + 0.8 for at in starts], minds), (session + 4.0, recalled)])
    _sorted(picture, starts, minds)
    _told(picture, agent.told, session)
    picture.keep(session + 3.4, label(560, 451, "It looks further", 13, MUTED, "start") + chip(684, 446, "search_memory", BLUE))
    return picture


class _Talk:
    """The conversation on the left, which moves up when it gets too long."""

    def __init__(self, picture: Diagram) -> None:
        self._picture = picture
        self._shapes: list[str] = []
        self._y = float(_TOP)
        self._moves: list[tuple[float, float]] = [(0, 0)]
        picture.define(f'<clipPath id="talk">{box(24, 54, 492, 418, 0, "")}</clipPath>')

    def heading(self, words: str, at: float) -> None:
        self._put(at, label(270, self._y + 12, words, 12, MUTED, weight=600), 24)

    def bubble(self, words: str, yours: bool, at: float) -> None:
        lines = wrap_evenly(words, 54)
        width = max(width_of(line, 14) for line in lines) + 28
        height = 20 * len(lines) + 14
        x, color = (504 - width, ORANGE) if yours else (36, BLUE)
        look = f'fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".45"'
        texts = (label(x + 14, self._y + 22 + 20 * number, line, 14, TEXT, "start") for number, line in enumerate(lines))
        self._put(at, box(x, self._y, width, height, 13, look) + "".join(texts), height + 9)

    def _put(self, at: float, shape: str, height: float) -> None:
        self._shapes.append(f'<g class="{self._picture.time.from_then_on(at)}">{shape}</g>')
        self._y += height
        if self._y - self._moves[-1][1] > _BOTTOM:
            if at - self._moves[-1][0] < 0.5:  # a heading and what is said below it move together
                at, _ = self._moves.pop()
            self._moves.append((at, self._y - _BOTTOM))

    def finish(self) -> None:
        end = self._picture.time.seconds
        frames = [(0.0, _up(0))]
        for (_, before), (at, after) in zip(self._moves, self._moves[1:]):
            frames += [(at - 0.05, _up(before)), (at + 0.3, _up(after))]
        frames += [(end - 0.02, _up(self._moves[-1][1])), (end, _up(0))]
        moving = self._picture.time.animate(frames)
        still = f'transform="translate(0 {-self._moves[-1][1]:g})"'
        self._picture.add(f'<g clip-path="url(#talk)"><g class="{moving}" {still}>{"".join(self._shapes)}</g></g>')


def _up(by: float) -> str:
    return f"transform:translateY({-by:g}px)"


def _closeness(picture: Diagram, moments: Sequence[tuple[float, Mind]]) -> None:
    """One bar for each piece of work: how likely it is that you come back to it soon."""
    picture.text(560, 72, "How close each piece of work is", 13, anchor="start")
    end = picture.time.seconds
    for number, name in enumerate(moments[-1][1].heat):
        known = [(at, mind) for at, mind in moments if name in mind.heat]
        y = 98 + 48 * number
        grow = picture.time.through([(0, "transform:scaleX(0)"), *((at, f"transform:scaleX({mind.heat[name]:.3f})") for at, mind in known)])
        still = f'transform="scale({known[-1][1].heat[name]:.3f} 1)"'
        picture.keep(
            known[0][0],
            label(560, y, name, 14, TEXT, "start", 600)
            + box(560, y + 9, 280, 8, 4, f'fill="{FRAME}"')
            + f'<g transform="translate(560 {y + 9})"><rect class="{grow}" {still} width="280" height="8" rx="4" fill="{GREEN}"/></g>',
        )
        begins = [at for at, _ in known] + [end - 0.7]
        spans = [(mind.layer[name], start, stop) for (_, mind), start, stop in zip(known, begins, begins[1:])]
        for layer, same in groupby(spans, key=lambda span: span[0]):
            windows = list(same)
            picture.show(windows[0][1] + 0.2, windows[-1][2], label(840, y, layer, 13, _color_of(layer), "end", 600), windows[-1] == spans[-1])


def _color_of(layer: str) -> Color:
    return GREEN if layer == "active" else MUTED


def _sorted(picture: Diagram, starts: Sequence[float], minds: Sequence[Mind]) -> None:
    """Which piece of work the message on the left belongs to. The one it was about is the closest."""
    known: set[str] = set()
    for at, mind in zip(starts, minds):
        work = max(mind.heat, key=mind.heat.__getitem__)
        where = "This goes on with" if work in known else "This begins"
        known |= mind.heat.keys()
        picture.show(at + 0.6, at + _EACH - 0.3, label(560, 272, where, 13, MUTED, "start") + chip(560, 300, work, GREEN))


def _told(picture: Diagram, told: Sequence[str], at: float) -> None:
    picture.behind(f'<path d="M560 246H840" stroke="{FRAME}" stroke-width="1.5"/>')
    picture.keep(at, label(560, 272, "What a new agent is told at once", 13, MUTED, "start"))
    y = 296
    for number, line in enumerate(told[:3]):
        rows = wrap(line, 43)
        shape = "".join(label(570, y + 17 * row, words, 12.5, TEXT, "start") for row, words in enumerate(rows))
        bar = box(560, y - 11, 3, 17 * len(rows) - 2, 1.5, f'fill="{BLUE}"')
        picture.keep(at + 0.5 + 0.4 * number, bar + shape)
        y += 17 * len(rows) + 8
