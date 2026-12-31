"""One message in a chat, until its answer is there and remembered."""

from docs.drawing.diagram import Diagram
from docs.drawing.palette import BLUE, GOLD, GREEN, KEPT, ORANGE, SAID, TEXT
from docs.drawing.shapes import label


def chat() -> Diagram:
    picture = Diagram(880, 386, 16, "A message goes from the page to your own Claude Code, which knows you before it answers, and asks before it changes something")
    picture.clears = [8.4, 15.4]
    picture.node(100, 76, 150, 84, "You", ["on the page, which", "you can close"], [(0.1, 0.7, ORANGE), (7.6, 8.6, GOLD), (13.4, 14.6, BLUE)])
    picture.node(320, 76, 190, 84, "Second Self", ["keeps the chat going,", "with or without you"], [(1.2, 1.6, ORANGE), (9.3, 9.6, ORANGE), (12.6, 13, BLUE)])
    picture.node(560, 76, 190, 84, "Claude Code", ["your own, with your", "login and settings"],
                 [(2.1, 2.6, ORANGE), (3.6, 4.1, GREEN), (5.6, 6, BLUE), (10.1, 10.5, ORANGE), (11.7, 12.2, BLUE)])  # fmt: skip
    picture.node(780, 76, 150, 84, "Your project", ["read, change,", "run the tests"], [(4.6, 5.1, BLUE), (11, 11.3, BLUE)])
    picture.node(560, 244, 190, 84, "Your memory", ["how you like to work,", "and what you are on"], [(2.6, 3.1, GREEN), (13, 14.6, GREEN)])
    picture.node(320, 244, 190, 84, "A card", ["what it wants to change,", "or a question"], [(6.6, 7.2, GOLD)])
    picture.edge([(175, 64), (224, 64)], [(0.6, 1.3, ORANGE), (8.6, 9.4, ORANGE)])
    picture.edge([(415, 64), (464, 64)], [(1.5, 2.2, ORANGE), (9.5, 10.2, ORANGE)])
    picture.edge([(655, 64), (704, 64)], [(4, 4.7, BLUE), (10.4, 11.1, BLUE)])
    picture.edge([(705, 88), (656, 88)], [(5, 5.7, BLUE), (11.2, 11.8, BLUE)])
    picture.edge([(465, 88), (416, 88)], [(12.1, 12.7, BLUE)])
    picture.edge([(225, 88), (176, 88)], [(12.9, 13.5, BLUE)])
    picture.edge([(545, 202), (545, 119)], [(3, 3.7, GREEN)])
    picture.edge([(590, 118), (590, 201)], [(12.2, 13.1, GREEN)])
    picture.edge([(490, 118), (490, 158), (320, 158), (320, 201)], [(5.9, 6.7, GOLD)])
    picture.edge([(225, 244), (100, 244), (100, 119)], [(7, 7.7, GOLD)])
    captions = (
        (0.1, 2.5, "You say something. It costs no key, and counts towards your plan."),
        (2.6, 4, "Claude waits for your memory, so it knows you from its first answer."),
        (4.1, 5.8, "Every step shows while it happens."),
        (5.9, 8.5, "It wants to change something. In Auto it decides what is safe, and asks about the rest."),
        (8.6, 10.3, "You allow it, or say what to do instead."),
        (10.4, 12, "It makes the change, and you see each line of it."),
        (12.1, 15.3, "The answer is there, and remembered like everything else."),
    )
    for start, end, words in captions:
        picture.show(start, end, label(440, 328, words, 14.5, TEXT), still=start < 1)
    picture.legend(SAID, KEPT, (BLUE, "What Claude does and answers"), (GOLD, "Your decision"))
    return picture
