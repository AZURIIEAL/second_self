"""An agent notes things about the invented developer, and the product says what it makes of them."""

from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Final

from docs.invented.history import SHOP, turn
from second_self.bootstrap import following, knowing
from second_self.character.application.errors import CharacterError
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository

HABIT: Final = "Wants the tests to run before a commit"
_GUESS: Final = "Likes Postgres more than SQLite"
_SAID: Final = ("run the tests before you commit", "tests first , then commit it", "you didnt run the tests before the commit , do that always")
_NEVER_SAID: Final = "I always use Postgres"


@dataclass(frozen=True, slots=True)
class Noted:
    statement: str
    quote: str
    sessions: int  # in how many it was shown so far
    known: bool
    refused: str  # why, or nothing


def noted() -> list[Noted]:
    with TemporaryDirectory() as folder, closing(connect(Path(folder) / "memory.db")) as database:
        SqliteTurnRepository(database).save(
            [turn(f"q{n}", f"s{n}", n * 86400.0, SHOP, said, "Done.") for n, said in enumerate(_SAID, 1)]
        )
        note = knowing(database, following(database, Path(folder))).note
        found = []
        for said in _SAID:
            trait = note.execute(HABIT, said)
            found.append(Noted(HABIT, said, trait.occasions, trait.standing == "earned", ""))
        try:
            note.execute(_GUESS, _NEVER_SAID)
        except CharacterError as error:
            found.append(Noted(_GUESS, _NEVER_SAID, 0, False, str(error)))
    return found
