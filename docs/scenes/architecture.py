"""Everything there is, and what goes through it."""

from docs.drawing.diagram import Diagram
from docs.drawing.palette import ASKED, BLUE, GREEN, KEPT, ORANGE, PURPLE, SAID, TOLD


def architecture() -> Diagram:
    picture = Diagram(880, 500, 13, "Your words go from Claude Code into the memory, and from there to every agent, to you, and to your group")
    picture.zone(180, 24, 480, 430, "Second Self: on this computer, no AI of its own", BLUE, below=True)
    picture.zone(680, 284, 180, 170, "Your group", PURPLE, below=True)
    picture.node(96, 225, 136, 90, "You", ["in your editor,", "or on the page"], [(0, 0.6, ORANGE), (7, 7.6, BLUE)])
    picture.node(96, 80, 136, 84, "Claude Code", ["keeps each session", "in a file"], [(1, 1.6, ORANGE), (7, 7.6, BLUE)])
    picture.node(300, 80, 200, 84, "Read", ["only what is new, without", "passwords and keys"], [(2, 2.6, ORANGE)])
    picture.node(540, 80, 200, 84, "Sort", ["which piece of work", "does this belong to?"], [(3, 3.6, ORANGE)])
    picture.node(540, 215, 200, 84, "Memory", ["one SQLite file in data/,", "never in git"], [(4, 4.9, GREEN), (9.6, 10.2, PURPLE)])
    picture.node(300, 215, 200, 84, "Weigh", ["how close is it,", "and what is open?"], [(5, 5.6, GREEN)])
    picture.node(300, 350, 200, 84, "Tell", ["MCP for agents, the page", "and the terminal for you"], [(6, 6.6, BLUE)])
    picture.node(540, 350, 200, 84, "Door", ["locked projects do", "not exist here"], [(8.8, 9.4, PURPLE), (10.6, 11.2, BLUE)])
    picture.node(770, 350, 148, 84, "Their agent", ["asks yours, and", "gets an answer"], [(7.9, 8.5, PURPLE), (11.5, 12.2, BLUE)])
    picture.node(770, 80, 148, 84, "Your projects", ["Second Self only", "looks at them"], [(3, 3.6, GREEN)])
    picture.node(770, 215, 148, 84, "Git", ["what is committed,", "and what is not"], [(3.8, 4.4, GREEN)])
    picture.edge([(96, 180), (96, 123)], [(0.5, 1.1, ORANGE)])
    picture.edge([(164, 80), (199, 80)], [(1.5, 2.1, ORANGE)])
    picture.edge([(400, 80), (439, 80)], [(2.5, 3.1, ORANGE)])
    picture.edge([(540, 122), (540, 172)], [(3.5, 4.1, GREEN)])
    picture.edge([(440, 215), (401, 215)], [(4.5, 5.1, GREEN)])
    picture.edge([(300, 257), (300, 307)], [(5.5, 6.1, GREEN)])
    picture.edge([(200, 340), (96, 340), (96, 271)], [(6.4, 7.1, BLUE)])
    picture.edge([(200, 362), (12, 362), (12, 80), (27, 80)], [(6.4, 7.1, BLUE)])
    picture.edge([(696, 340), (641, 340)], [(8.4, 8.9, PURPLE)])
    picture.edge([(525, 308), (525, 258)], [(9.3, 9.7, PURPLE)])
    picture.edge([(555, 257), (555, 307)], [(10.1, 10.7, GREEN)])
    picture.edge([(640, 364), (695, 364)], [(11.1, 11.6, BLUE)])
    picture.edge([(770, 122), (770, 172)], [(3.4, 4, GREEN)])
    picture.edge([(696, 215), (641, 215)], [(4.2, 4.8, GREEN)])
    picture.legend(SAID, KEPT, TOLD, ASKED)
    return picture
