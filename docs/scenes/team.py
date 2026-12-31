"""Somebody else's agent asks yours, about an open project and about a locked one."""

from typing import Final

from docs.drawing.diagram import Diagram
from docs.drawing.palette import BLUE, GREEN, KEPT, MUTED, PURPLE, RED, TEXT
from docs.drawing.shapes import label, wrap
from second_self.team.application.refusals import told
from second_self.team.domain.models.group import Group
from second_self.team.domain.models.refusal import Refusal

_LOCKED: Final = "job-letters"
_SECOND: Final = 10.0


def team() -> Diagram:
    picture = Diagram(880, 520, 17, "A question goes through the door and the locks to an agent that can only read one project. A locked project does not exist")
    picture.clears = [9.4, 16.4]
    again = _SECOND
    refusal = told(Refusal.LOCKED, Group(name="Studio Two", me="Abe", port=0), _LOCKED, ["shop", "blog"])
    picture.zone(20, 24, 210, 396, "Your friend's computer", PURPLE)
    picture.zone(250, 24, 610, 396, "Your computer", BLUE)
    picture.node(125, 110, 170, 84, "Their agent", ["asks, instead of", "guessing"],
                 [(0.1, 0.7, PURPLE), (8.3, 9.3, BLUE), (again + 0.1, again + 0.7, PURPLE), (again + 4.8, again + 6.2, RED)])  # fmt: skip
    picture.node(360, 110, 170, 84, "Door", ["encrypted, and only", "for your group"], [(1.3, 1.8, PURPLE), (again + 1.3, again + 1.8, PURPLE)])
    picture.node(575, 110, 180, 84, "Is it open?", ["decided here, not", "by an agent"], [(2.3, 2.8, PURPLE), (again + 2.3, again + 3, RED)])
    picture.node(770, 110, 148, 84, "Your memory", ["of this one", "project"], [(3.3, 3.9, GREEN)])
    picture.node(770, 235, 148, 84, "A copy", ["of the committed", "code, no .env"], [(4.3, 4.9, GREEN)])
    picture.node(575, 235, 180, 84, "Your Claude Code", ["can read this,", "and nothing else"], [(5.3, 5.9, BLUE)])
    picture.node(575, 360, 180, 84, "Filter", ["takes out passwords,", "keys and your address"], [(6.3, 6.8, BLUE)])
    picture.node(360, 360, 170, 84, "Log", ["every word,", "for you to read"], [(7.3, 7.9, BLUE), (again + 3.6, again + 4.2, RED)])
    picture.edge([(210, 110), (274, 110)], [(0.6, 1.4, PURPLE), (again + 0.6, again + 1.4, PURPLE)])
    picture.edge([(445, 110), (484, 110)], [(1.7, 2.4, PURPLE), (again + 1.7, again + 2.4, PURPLE)])
    picture.edge([(665, 110), (695, 110)], [(2.8, 3.4, GREEN)])
    picture.edge([(770, 152), (770, 192)], [(3.8, 4.4, GREEN)])
    picture.edge([(696, 235), (666, 235)], [(4.8, 5.4, GREEN)])
    picture.edge([(575, 277), (575, 317)], [(5.8, 6.4, BLUE)])
    picture.edge([(485, 360), (446, 360)], [(6.8, 7.4, BLUE)])
    picture.edge([(275, 360), (125, 360), (125, 153)], [(7.7, 8.5, BLUE), (again + 4, again + 4.9, RED)])
    picture.edge([(520, 152), (520, 174), (360, 174), (360, 317)], [(again + 2.8, again + 3.7, RED)])

    _caption(picture, 0.1, 9.3, "\u201cHow does the login in shop work, and can I use it here?\u201d", BLUE,
             "Answered from your memory and your code. You can read every word of it in the log.", 6.8, still=True)  # fmt: skip
    _caption(picture, again + 0.1, again + 6.3, f"\u201cWhat is in {_LOCKED}?\u201d", RED, refusal, again + 3.4)
    picture.legend((PURPLE, "A question"), KEPT, (BLUE, "The answer"), (RED, "Locked, or not there: it sounds the same"))
    return picture


def _caption(picture: Diagram, start: float, end: float, asked: str, color: str, answer: str, at: float, still: bool = False) -> None:
    picture.show(start, end, label(440, 446, asked, 15, TEXT, weight=600), still)
    lines = "".join(label(440, 470 + 18 * row, line, 14, color if color == RED else MUTED) for row, line in enumerate(wrap(answer, 110)))
    picture.show(at, end, lines, still)
