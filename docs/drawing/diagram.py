import math
from collections.abc import Iterable, Sequence
from html import escape
from typing import Final, TypeAlias

from docs.drawing.palette import BACKDROP, BORDER, FRAME, LINE, MUTED, PANEL, TEXT, Color
from docs.drawing.shapes import Point, box, label, rounded_path, width_of
from docs.drawing.timeline import Frame, Timeline

Run: TypeAlias = tuple[float, float, Color]  # from this second to that one, in this colour

_FONTS: Final = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
_HALO: Final = (
    '<filter id="halo" x="-25%" y="-50%" width="150%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
)
_DOT: Final = ((17, 0.2, 0), (9, 1, 0), (6.4, 0.45, 9), (4.4, 0.22, 17))  # width, opacity, how far behind: glow, head, tail


class Diagram:
    """A picture with boxes, arrows and a time at which each of them lights up."""

    def __init__(self, width: int, height: int, seconds: float, title: str) -> None:
        self.width = width
        self.height = height
        self.title = title
        self.time = Timeline(seconds)
        self.clears = [seconds - 0.5]  # when the lit arrows go dark again
        self._zones: list[str] = []
        self._back: list[str] = []  # arrows run behind the boxes
        self._front: list[str] = []
        self._definitions: list[str] = [_HALO]

    def behind(self, *shapes: str) -> None:
        self._back += shapes

    def add(self, *shapes: str) -> None:
        self._front += shapes

    def define(self, shape: str) -> None:
        self._definitions.append(shape)

    def text(
        self, x: float, y: float, words: str, size: float = 14, color: Color = MUTED, anchor: str = "middle", weight: int = 400
    ) -> None:
        self.add(label(x, y, words, size, color, anchor, weight))

    def show(self, start: float, end: float, shape: str, still: bool = False) -> None:
        """Only there from `start` to `end`. `still`: also there for people who switched animations off."""
        self.add(f'<g class="{self.time.lit([(start, end)], 0.2, 0.2)}" opacity="{int(still)}">{shape}</g>')

    def keep(self, start: float, shape: str) -> None:
        """There from `start` on."""
        self.add(f'<g class="{self.time.from_then_on(start)}">{shape}</g>')

    def zone(self, x: float, y: float, width: float, height: float, name: str, color: Color, below: bool = False) -> None:
        look = f'fill="{color}" fill-opacity=".04" stroke="{color}" stroke-opacity=".55" stroke-dasharray="5 4"'
        self._zones.append(box(x, y, width, height, 14, look))
        self.add(label(x + 16, y + height - 14 if below else y + 25, name.upper(), 11.5, color, "start", 700, ".08em"))

    def legend(self, *items: tuple[Color, str]) -> None:
        x = 28.0
        for color, words in items:
            self.add(f'<circle cx="{x:g}" cy="{self.height - 22}" r="4.5" fill="{color}"/>')
            self.text(x + 12, self.height - 18, words, 12, anchor="start")
            x += 42 + width_of(words, 12)

    def node(
        self, x: float, y: float, width: float, height: float, title: str, lines: Sequence[str] = (), lit: Iterable[Run] = ()
    ) -> None:
        """A box with its middle at x, y. It glows in each run."""
        left, top = x - width / 2, y - height / 2
        self.add(box(left, top, width, height, 8, f'fill="{PANEL}" stroke="{BORDER}"'))
        for color, windows in _by_color(lit).items():
            look = f'fill="{color}" fill-opacity=".16" stroke="{color}" stroke-width="1.5" filter="url(#halo)"'
            self.add(f'<g class="{self.time.lit(windows)}" opacity="0">{box(left, top, width, height, 8, look)}</g>')
        first = y + 5 - 9 * len(lines)
        self.text(x, first, title, 15, TEXT, weight=600)
        for number, line in enumerate(lines, 1):
            self.text(x, first + 18 * number + 1, line, 12.5)

    def edge(self, points: Sequence[Point], runs: Sequence[Run] = ()) -> None:
        """An arrow. In each run a dot travels along it, and leaves it lit."""
        path, length = rounded_path(points)
        (x0, y0), (x1, y1) = points[-2:]
        turn = math.degrees(math.atan2(y1 - y0, x1 - x0))
        self.behind(
            f'<path d="{path}" fill="none" stroke="{LINE}" stroke-width="1.5"/>',
            f'<path d="M0 0L-8 -3.5V3.5Z" fill="{LINE}" transform="translate({x1:g} {y1:g}) rotate({turn:g})"/>',
        )
        self._light(path, runs)
        for color, windows in _by_color(runs).items():
            self._send_dot(path, length, color, windows)

    def svg(self) -> str:
        shapes = "\n".join([*self._zones, *self._back, *self._front])
        look = f'fill="{BACKDROP}" stroke="{FRAME}"'
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}" role="img" font-family="{_FONTS}">\n'
            f"<title>{escape(self.title, quote=False)}</title>\n<style>\n{self.time.css()}\n</style>\n"
            f"<defs>{''.join(self._definitions)}</defs>\n"
            f"{box(0.5, 0.5, self.width - 1, self.height - 1, 12, look)}\n{shapes}\n</svg>\n"
        )

    def _light(self, path: str, runs: Sequence[Run]) -> None:
        dark_at = 0.0
        for start, end, color in runs:
            if start < dark_at:  # a second trip finds the arrow already lit
                continue
            dark_at = next(moment for moment in self.clears if moment >= end)
            drawn, full = "stroke-dashoffset:1px;opacity:", "stroke-dashoffset:0px;opacity:"
            frames: list[Frame] = [
                (0, drawn + "0"), (start, drawn + "0"), (start + 0.001, drawn + "1"), (end, full + "1"),
                (dark_at, full + "1"), (dark_at + 0.4, full + "0"), (self.time.seconds, full + "0"),
            ]  # fmt: skip
            self.behind(
                f'<path class="{self.time.animate(frames)}" d="{path}" fill="none" stroke="{color}" stroke-width="2" '
                'pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" opacity="0"/>'
            )

    def _send_dot(self, path: str, length: float, color: Color, windows: Iterable[tuple[float, float]]) -> None:
        windows = list(windows)
        for width, opacity, behind in _DOT:
            start = 12 + behind
            hidden, gone = f"stroke-dashoffset:{start}px", f"stroke-dashoffset:{start - length - 40:.1f}px"
            frames: list[Frame] = [(0, hidden)]
            for begins, ends in windows:
                frames += [(begins, hidden), (ends, gone), (ends + 0.001, hidden)]
            moving = self.time.animate([*frames, (self.time.seconds, hidden)])
            self.behind(
                f'<path class="{moving}" d="{path}" fill="none" stroke="{color}" stroke-width="{width:g}" stroke-opacity="{opacity:g}" '
                f'stroke-linecap="round" stroke-dasharray=".1 {2 * length + 200:.0f}" stroke-dashoffset="{start}"/>'
            )


def _by_color(runs: Iterable[Run]) -> dict[Color, list[tuple[float, float]]]:
    windows: dict[Color, list[tuple[float, float]]] = {}
    for start, end, color in runs:
        windows.setdefault(color, []).append((start, end))
    return windows
