"""How much of the memory an agent gets, and when."""

from docs.drawing.diagram import Diagram
from docs.drawing.palette import BLUE, GREEN, PURPLE


def told() -> Diagram:
    picture = Diagram(880, 480, 15, "An agent is told a little when it connects, more when it asks, and finds the rest by searching")
    picture.clears = [4.6, 9.2, 14.4]
    you, now, old = (0.1, 1.0), (4.9, 5.7), (9.5, 10.2)
    picture.node(170, 68, 280, 74, "How you like to work", ["shown three times, or confirmed by you"], [(*you, BLUE)])
    picture.node(170, 160, 280, 74, "Active", ["what you are on now, often several things"], [(*you, BLUE), (*now, GREEN), (13.5, 14.4, PURPLE)])
    picture.node(170, 252, 280, 74, "Recent", ["what you have stepped away from"], [(*now, GREEN)])
    picture.node(170, 344, 280, 74, "Archive", ["everything older, nothing is thrown away"], [(*old, PURPLE)])
    picture.node(505, 84, 210, 84, "On connecting", ["without being asked,", "2000 letters at most"], [(1.7, 2.6, BLUE)])
    picture.node(505, 206, 210, 84, "current_work", ["active in detail, recent", "in one line each"], [(6.4, 7.3, GREEN)])
    picture.node(505, 312, 210, 62, "search_memory", ["even misspelled"], [(10.9, 11.5, PURPLE)])
    picture.node(505, 402, 210, 62, "recall_work", ["one of them, in full"], [(12, 12.6, PURPLE)])
    picture.node(772, 206, 160, 100, "Any agent", ["Claude Code, or another", "that speaks MCP"], [(3.4, 4.4, BLUE), (8, 9, GREEN), (13.3, 14.4, PURPLE)])

    picture.edge([(310, 68), (399, 68)], [(0.8, 1.8, BLUE)])
    picture.edge([(310, 146), (355, 146), (355, 102), (399, 102)], [(0.8, 1.8, BLUE)])
    picture.edge([(310, 174), (355, 174), (355, 194), (399, 194)], [(5.5, 6.5, GREEN)])
    picture.edge([(310, 252), (355, 252), (355, 220), (399, 220)], [(5.5, 6.5, GREEN)])
    picture.edge([(310, 344), (355, 344), (355, 312), (399, 312)], [(10, 11, PURPLE)])
    picture.edge([(505, 343), (505, 370)], [(11.5, 12.1, PURPLE)])
    picture.edge([(610, 84), (772, 84), (772, 155)], [(2.4, 3.5, BLUE)])
    picture.edge([(610, 206), (691, 206)], [(7.1, 8.1, GREEN)])
    picture.edge([(610, 402), (772, 402), (772, 257)], [(12.4, 13.4, PURPLE)])
    picture.edge([(400, 412), (14, 412), (14, 160), (29, 160)], [(12.4, 13.6, PURPLE)])
    picture.text(206, 430, "fresh in mind again", 12.5)
    picture.legend((BLUE, "Told at once"), (GREEN, "When it asks about now"), (PURPLE, "When it looks for something older"))
    return picture
