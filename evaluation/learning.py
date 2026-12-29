"""Let a fresh agent read past messages and note what they show about the developer.

What it notes goes through the same door as in daily use, so a quote that the developer
never said is refused here too.
"""

import json
import tempfile
from collections.abc import Sequence
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from evaluation.fresh_agent import json_part
from second_self.bootstrap import following, knowing
from second_self.character.application.dto.known_trait import KnownTrait
from second_self.character.application.errors import CharacterError
from second_self.work.domain.models.turn import Turn
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository

_LONGEST = 600  # letters of one message: what comes after is mostly pasted output

_TASK = """Below is everything a developer typed to their coding agents, one session after another, and what they
picked when an agent asked them to choose ("question → picked (not: what they turned down)").

Find what is lastingly true of how they work, what they like, and how they decide, so that an agent in a new
project could make the choices they would make. Good traits would hold in any project and change what an agent
does. Leave out: facts about one project, moods, spelling, and anything private that has nothing to do with how
they want work done, such as pay, health, family or citizenship. Look for what they turn down as well as what
they pick. Do not repeat a trait in other words, and do not flatter.
Give the 12 that matter most, or fewer.

For each trait, copy 1 to 4 quotes that show it, each from another session where possible. A quote is an exact,
unbroken piece of one message, at least three words, typing mistakes included. A pick is quoted in full as
"question → picked", without the part in brackets.

Answer with JSON only: [{"statement": "one short sentence", "quotes": ["...", "..."]}]

"""


@dataclass(frozen=True, slots=True)
class Learned:
    traits: list[KnownTrait]
    refused: list[str]  # quotes that are not the developer's words


def question_about(turns: Sequence[Turn]) -> str:
    """What to ask a fresh agent, to have it read these turns."""
    lines: list[str] = []
    session = ""
    for turn in turns:
        if turn.session != session:
            session = turn.session
            lines.append(f"\n## Session in {turn.project.rsplit('/', 1)[-1]}")
        lines.append(f"- {' '.join(turn.text.split())[:_LONGEST]}")
        for choice in turn.choices:
            turned_down = " | ".join(option for option in choice.options if option not in choice.picked)
            lines.append(f"- {' '.join(choice.question.split())} → {choice.picked} (not: {turned_down})")
    return _TASK + "\n".join(lines)


def note_all(turns: Sequence[Turn], answer: str) -> Learned:
    """Keep what the agent found, in a memory that exists only for this and holds only these turns."""
    found: list[dict[str, str | list[str]]] = json.loads(json_part(answer))
    refused: list[str] = []
    with tempfile.TemporaryDirectory() as empty, closing(connect(Path(empty) / "learning.db")) as database:
        SqliteTurnRepository(database).save(turns)
        character = knowing(database, following(database, Path(empty)))
        for trait in found:
            for quote in trait["quotes"]:
                try:
                    character.note.execute(str(trait["statement"]), quote)
                except CharacterError:
                    refused.append(quote)
        return Learned(character.know.execute(only_earned=False), refused)
