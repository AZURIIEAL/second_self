"""Which part of the code uses which, read from its import lines."""

import ast
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path
from typing import Final

from docs.drawing.diagram import Diagram
from docs.drawing.palette import BLUE, BORDER, GREEN, PANEL, TEXT, Color
from docs.drawing.shapes import Point, box, label

_CODE: Final = Path(__file__).resolve().parents[2] / "src" / "second_self"
_AREAS: Final = ("conversation", "team", "memory", "character", "work")
_WAYS_IN: Final = ("web", "cli", "mcp", "network")
_LAYERS: Final = ("application", "domain", "infrastructure")
_COLUMNS: Final = (110, 330, 550, 770)
_SHOWN: Final = ("web", "mcp", "network", "team application", "team infrastructure", "work infrastructure")
_EACH: Final = 3.0
_WIDE, _HIGH = 170, 40


def structure() -> Diagram:
    spots = _spots()
    uses = _uses(spots)
    picture = Diagram(880, 470, _EACH * len(_SHOWN), "Every way in goes through an application layer, and everything points towards the domain")
    headings = (("Ways in", "parse and print"), ("Application", "one action per file"), ("Domain", "pure rules"), ("Infrastructure", "files, database, git"))
    for column, (name, what) in zip(_COLUMNS, headings, strict=True):
        picture.text(column, 44, name, 15, TEXT, weight=600)
        picture.text(column, 63, what, 12.5)
    for x, y in spots.values():
        picture.add(box(x - _WIDE / 2, y - _HIGH / 2, _WIDE, _HIGH, 8, f'fill="{PANEL}" stroke="{BORDER}"'))
    for number, part in enumerate(_SHOWN):
        color = GREEN if part.endswith("infrastructure") else BLUE
        start = _EACH * number
        lit = picture.time.lit([(start + 0.05, start + _EACH - 0.4)], 0.2, 0.3)
        picture.add(f'<g class="{lit}" opacity="0">{_lit(part, spots, uses, color)}</g>')
    for part, (x, y) in spots.items():
        picture.text(x, y + 5, part.split()[0] + "/", 14, TEXT, weight=600)
    picture.text(440, 414, "Lit: everything it needs. Lines: what it imports itself. Only bootstrap.py, which connects the parts, sees them all.", 13)
    picture.legend((BLUE, "From a way in, or an action"), (GREEN, "From a real version of what the domain asks for"))
    return picture


def _spots() -> dict[str, Point]:
    rows = {area: 108 + 62 * number for number, area in enumerate(_AREAS)}
    spots: dict[str, Point] = {way: (_COLUMNS[0], 139 + 62 * number) for number, way in enumerate(_WAYS_IN)}
    for x, layer in zip(_COLUMNS[1:], _LAYERS, strict=True):
        spots |= {f"{area} {layer}": (x, y) for area, y in rows.items() if (_CODE / area / layer).is_dir()}
    return spots


def _uses(spots: Mapping[str, Point]) -> dict[str, set[str]]:
    uses: dict[str, set[str]] = {part: set() for part in spots}
    for file in sorted(_CODE.rglob("*.py")):
        part = _part_of(file.relative_to(_CODE).with_suffix("").parts)
        if part in uses:
            uses[part] |= {other for other in map(_part_of, _imported(file)) if other in uses and other != part}
    return uses


def _imported(file: Path) -> Iterator[tuple[str, ...]]:
    for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("second_self."):
            yield tuple(node.module.split(".")[1:])


def _part_of(path: tuple[str, ...]) -> str:
    if len(path) < 2:
        return ""
    return path[1] if path[0] == "interfaces" else f"{path[0]} {path[1]}"


def _needed(part: str, uses: Mapping[str, Iterable[str]]) -> list[str]:
    needed = [part]
    for one in needed:  # grows while it is read
        needed += [other for other in sorted(uses[one]) if other not in needed]
    return needed


def _lit(part: str, spots: Mapping[str, Point], uses: Mapping[str, Iterable[str]], color: Color) -> str:
    shapes = ""
    for one in _needed(part, uses):
        x, y = spots[one]
        look = f'fill="{color}" fill-opacity="{0.3 if one == part else 0.12}" stroke="{color}" stroke-width="1.5" filter="url(#halo)"'
        shapes += box(x - _WIDE / 2, y - _HIGH / 2, _WIDE, _HIGH, 8, look)
    return shapes + "".join(_line(spots[part], spots[other], color) for other in sorted(uses[part]))


def _line(start: Point, end: Point, color: Color) -> str:
    (x, y), (to_x, to_y) = start, end
    side = _WIDE / 2
    if x == to_x:  # to another area in the same column: around the side
        around = max(4, x - side - 34)
        path = f"M{x - side:g} {y:g}C{around:g} {y:g} {around:g} {to_y:g} {x - side:g} {to_y:g}"
    else:
        way = 1 if to_x > x else -1
        middle = (x + to_x) / 2
        path = f"M{x + way * side:g} {y:g}C{middle:g} {y:g} {middle:g} {to_y:g} {to_x - way * side:g} {to_y:g}"
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2"/>'
