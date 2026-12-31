"""What a new agent gets to know about the invented work, told by the product itself."""

from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from docs.invented.history import SHOP, WHY_A_CODE, history
from second_self.bootstrap import following, remembering
from second_self.interfaces.mcp.introduction import introduction
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository


@dataclass(frozen=True, slots=True)
class Agent:
    told: tuple[str, ...]  # line by line, as soon as it connects
    found: str  # the piece of work that a search for WHY_A_CODE finds first
    answer: str  # what was reported there


def new_agent() -> Agent:
    with TemporaryDirectory() as folder, closing(connect(Path(folder) / "memory.db")) as database:
        SqliteTurnRepository(database).save(history())
        memory = remembering(following(database, Path(folder)))
        text = introduction((), memory.glance.execute(SHOP))
        found = memory.search.execute(WHY_A_CODE)[0]
    lines = tuple(line.removeprefix("- ") for line in text.splitlines() if line.startswith("- "))
    return Agent(lines, found.work.name, found.excerpts[0].outcome)
