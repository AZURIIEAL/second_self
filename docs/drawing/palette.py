"""The colours of every diagram. Boxes stay grey, and colour says what is moving."""

from typing import Final, TypeAlias

Color: TypeAlias = str

BACKDROP: Final = "#0d1117"
PANEL: Final = "#151b23"
FRAME: Final = "#30363d"
BORDER: Final = "#3d444d"
LINE: Final = "#656c76"
TEXT: Final = "#e6edf3"
MUTED: Final = "#9198a1"

ORANGE: Final = "#f0883e"
BLUE: Final = "#4493f8"
GREEN: Final = "#3fb950"
PURPLE: Final = "#a371f7"
RED: Final = "#f85149"
GOLD: Final = "#d29922"

# What a colour means is the same in every diagram that has it in its legend.
SAID: Final = (ORANGE, "What you say")
KEPT: Final = (GREEN, "What is remembered")
TOLD: Final = (BLUE, "What agents are told")
ASKED: Final = (PURPLE, "A question from your group")

# Parts of one bar, in this order: a little darker than the rest, and chosen so that neighbours
# also look different to people who see fewer colours.
PARTS: Final = ("#2ea043", "#8957e5", "#db6d28", "#388bfd")
