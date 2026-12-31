"""Which piece of work does a message belong to? Each clue adds to a bar, and the longest one wins."""

from typing import Final

from docs.drawing.diagram import Diagram
from docs.drawing.palette import FRAME, GREEN, MUTED, PARTS, TEXT
from docs.drawing.shapes import box, chip, label, width_of
from docs.invented.clues import NEW, Clues, Weighed, examples

_EACH: Final = 4.4
_LEFT: Final = 220
_SCALE: Final = 290  # for a score of 1
_WHY: Final = (
    "The same files, and the words agree.",
    "These words say nothing, but the session does. A short message needs little to join.",
    "One file in common is not enough, so this is new work.",
    "The words are misspelled, and still look alike.",
)


def threads() -> Diagram:
    weighed = examples()
    picture = Diagram(880, 350, _EACH * len(weighed), "Four messages, each held against the work there is. The clues decide which piece of work it joins")
    for number, (example, why) in enumerate(zip(weighed, _WHY, strict=True)):
        start = _EACH * number
        picture.show(start, start + _EACH - 0.25, _one(picture, example, why, start), still=number == 0)
    names = ("The moment and the session", "The files", "Your words", "The agent's words")
    picture.legend(*zip(PARTS, names, strict=True))
    return picture


def _one(picture: Diagram, example: Weighed, why: str, start: float) -> str:
    shapes = label(440, 48, f"\u201c{example.said}\u201d", 18, TEXT, weight=600)
    needed = _LEFT + _SCALE * example.bar
    for row, clues in enumerate(example.clues):
        y = 100 + 46 * row
        shapes += _bar(picture, clues, y, start, clues.work == example.winner) if clues.score else _elsewhere(clues.work, y, needed)
    shapes += f'<path d="M{needed:g} 76V214" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="6 4"/>'
    shapes += label(needed, 232, f"needed to join: {example.bar:.2f}", 12.5)
    if example.winner == NEW:
        shapes += label(_LEFT - 16, 263, NEW, 14, TEXT, "end", 600) + chip(_LEFT, 258, "begins here", GREEN)
    return shapes + label(440, 298, why, 14)


def _elsewhere(work: str, y: float, needed: float) -> str:
    """Work in another project cannot be meant."""
    start = _LEFT + 12 if needed > _LEFT + 130 else needed + 12  # beside the dashed line, not under it
    return label(_LEFT - 16, y + 5, work, 14, MUTED, "end") + label(start, y + 5, "in another project", 13, MUTED, "start")


def _bar(picture: Diagram, clues: Clues, y: float, start: float, won: bool) -> str:
    shapes = label(_LEFT - 16, y + 5, clues.work, 14, TEXT if won else MUTED, "end", 600 if won else 400)
    shapes += f'<path d="M{_LEFT} {y - 16:g}V{y + 16:g}" stroke="{FRAME}" stroke-width="1.5"/>'
    x, parts = 0.0, ""
    for color, amount in zip(PARTS, (clues.moment, clues.files, clues.said, clues.reply), strict=True):
        width = amount * _SCALE
        if width > 3:
            parts += box(x, 0, width - 2, 20, 3, f'fill="{color}"')  # the gap keeps neighbours apart
        x += width
    grow = picture.time.through([(0, "transform:scaleX(0)"), (start + 0.2, "transform:scaleX(1)")], 0.9)
    shapes += f'<g transform="translate({_LEFT} {y - 10:g})"><g class="{grow}">{parts}</g></g>'
    score = f"{clues.score:.2f}"
    shapes += label(_LEFT + x + 8, y + 5, score, 14, TEXT if won else MUTED, "start", 600 if won else 400)
    return shapes + (chip(_LEFT + x + 20 + width_of(score, 14), y, "joins", GREEN) if won else "")
