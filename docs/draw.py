"""Draw the animated diagrams of README.md and TEAM.md again.

    python -m docs.draw     writes docs/diagrams/*.svg

They are plain pictures that move with CSS, so they play on GitHub. The work, the messages and the
scores in them are invented, but what is made of them comes from the real code: run this again after
a change to tracking, heat, search, what agents are told, or the structure.
"""

from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Final

from docs.drawing.diagram import Diagram
from docs.scenes.architecture import architecture
from docs.scenes.chat import chat
from docs.scenes.heat import heat_curve
from docs.scenes.hero import hero
from docs.scenes.structure import structure
from docs.scenes.team import team
from docs.scenes.threads import threads
from docs.scenes.told import told
from docs.scenes.traits import traits

FOLDER: Final = Path(__file__).resolve().parent / "diagrams"
SCENES: Final[Mapping[str, Callable[[], Diagram]]] = {
    "hero": hero,
    "architecture": architecture,
    "threads": threads,
    "heat": heat_curve,
    "told": told,
    "traits": traits,
    "chat": chat,
    "team": team,
    "structure": structure,
}


def main() -> None:
    FOLDER.mkdir(exist_ok=True)
    for name, scene in SCENES.items():
        svg = scene().svg()
        (FOLDER / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
        print(f"{name}.svg  {len(svg) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
