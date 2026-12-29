import json
from collections.abc import Mapping
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Self

from second_self.work.domain.models.ids import TurnId
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.relocation import relocate
from second_self.work.infrastructure.sqlite.database import connect
from second_self.work.infrastructure.sqlite.project_move_repository import SqliteProjectMoveRepository
from second_self.work.infrastructure.sqlite.turn_repository import SqliteTurnRepository


@dataclass(frozen=True, slots=True)
class LabelledHistory:
    """Real turns, with hand-marked answers for some of them, written as "project: task"."""

    turns: list[Turn]
    truth: Mapping[TurnId, str]

    @classmethod
    def load(cls, database: Path, labels: Path) -> Self:
        with closing(connect(database)) as db:
            turns = relocate(SqliteTurnRepository(db).all(), SqliteProjectMoveRepository(db).all())
        groups: dict[str, dict[str, str]] = json.loads(labels.read_text(encoding="utf-8"))
        return cls(turns, {TurnId(turn): name for group in groups.values() for turn, name in group.items()})

    def by_project(self) -> dict[str, dict[TurnId, str]]:
        projects: dict[str, dict[TurnId, str]] = {}
        for turn, name in self.truth.items():
            projects.setdefault(name.split(":")[0], {})[turn] = name
        return projects
