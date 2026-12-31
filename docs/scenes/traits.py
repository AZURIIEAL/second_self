"""How something about you comes to be known: only by your own words, and only after three sessions."""

from typing import Final

from docs.drawing.diagram import Diagram
from docs.drawing.palette import BACKDROP, BLUE, FRAME, GREEN, LINE, MUTED, ORANGE, RED, SAID, TEXT
from docs.drawing.shapes import label
from docs.invented.traits import noted

_EACH: Final = 4.2
_NEEDED: Final = 3


def traits() -> Diagram:
    steps = noted()
    starts = [_EACH * number for number in range(len(steps))]
    picture = Diagram(880, 372, _EACH * len(steps) + 0.3, "Something is known about you after you said it in three sessions. What you never said is refused")
    picture.clears = [start + _EACH - 0.4 for start in starts]
    proven = [(start, step) for start, step in zip(starts, steps) if not step.refused]
    refused = [start for start, step in zip(starts, steps) if step.refused]
    known = [start for start, step in proven if step.known]
    picture.node(110, 84, 160, 84, "An agent notes", ["something about you,", "and quotes you"], [(start + 0.1, start + 0.6, ORANGE) for start in starts])
    picture.node(330, 84, 170, 84, "Did you say it?", ["in exactly these words,", "in your own history"],
                 [*((start + 1.2, start + 1.7, ORANGE) for start, _ in proven), *((start + 1.2, start + _EACH - 0.6, RED) for start in refused)])  # fmt: skip
    picture.node(550, 84, 160, 84, "Noticed", ["in this many sessions", ""], [(start + 2.2, start + 2.8, GREEN) for start, _ in proven])
    picture.node(765, 84, 160, 84, "Known", ["every agent is told,", "and follows it"], [(start + 3, start + _EACH - 0.6, BLUE) for start in known])
    picture.edge([(190, 84), (244, 84)], [(start + 0.5, start + 1.3, ORANGE) for start in starts])
    picture.edge([(415, 84), (469, 84)], [(start + 1.6, start + 2.3, GREEN) for start, _ in proven])
    picture.edge([(630, 84), (684, 84)], [(start + 2.6, start + 3.1, BLUE) for start in known])

    for number in range(_NEEDED):
        x = 530 + 20 * number
        picture.add(f'<circle cx="{x}" cy="109" r="5" fill="{BACKDROP}" stroke="{LINE}" stroke-width="1.5"/>')
        picture.keep(starts[number] + 2.2, f'<circle cx="{x}" cy="109" r="5" fill="{GREEN}"/>')

    picture.behind(f'<path d="M60 160H820" stroke="{FRAME}" stroke-width="1.5"/>')
    for start, step in zip(starts, steps):
        still = step.known  # with animations off, the last step that was believed
        result, color = (step.refused, RED) if step.refused else (
            ("Known from now on. You can always reword it, or say it is not true.", BLUE) if step.known
            else (f"Shown in {step.sessions} of {_NEEDED} sessions. One remark made in a hurry is not a habit.", MUTED)
        )  # fmt: skip
        until = start + _EACH - 0.3
        picture.show(start + 0.1, until, label(440, 200, step.statement, 17, TEXT, weight=600), still)
        whose = "you said" if not step.refused else "the agent says you said"
        picture.show(start + 0.1, until, label(440, 236, f"{whose}: \u201c{step.quote}\u201d", 15, ORANGE), still)
        picture.show(start + 1.7, until, label(440, 284, result, 14, color), still)
    picture.legend(SAID, (GREEN, "Proven by your words"), (BLUE, "Told to every agent"), (RED, "Refused"))
    return picture
