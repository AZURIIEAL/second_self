import sqlite3
from collections.abc import Sequence
from typing import Final

from second_self.team.domain.models.happening import Happening
from second_self.team.domain.models.happening_kind import HappeningKind
from second_self.team.domain.models.ids import MemberId, QuestionId
from second_self.team.domain.models.log_part import LogPart
from second_self.team.domain.models.log_search import LogSearch
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.visit import Visit
from second_self.team.domain.ports.log import Log
from second_self.team.infrastructure.sqlite.question_row import COLUMNS, question_of, row_of
from second_self.team.infrastructure.sqlite.visit_repository import VISITS, visit_of

_NEEDS: Final = "direction = 'in' AND state IN ('unsure', 'prepared')"
_PARTS: Final = {LogPart.IN: "direction = 'in'", LogPart.OUT: "direction = 'out'", LogPart.NEEDS: _NEEDS}
_MARKS: Final = ", ".join("?" * len(COLUMNS.split(",")))


class SqliteLog(Log):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def keep(self, question: Question) -> None:
        with self._db:
            self._db.execute(f"INSERT OR REPLACE INTO questions ({COLUMNS}) VALUES ({_MARKS})", row_of(question))

    def give_up(self, question: Question) -> None:
        with self._db:
            self._db.execute(
                "UPDATE questions SET state = ?, why = ?, doing = '' WHERE id = ? AND state = 'working'",
                (question.state.value, question.why, question.id),
            )

    def note(self, happening: Happening) -> None:
        with self._db:
            self._db.execute(
                "INSERT INTO happenings (at, kind, person, project, detail) VALUES (?, ?, ?, ?, ?)",
                (happening.at, happening.kind.value, happening.person, happening.project, happening.detail),
            )

    def find(self, id: QuestionId) -> Question | None:
        return next(iter(self._questions("id = ?", id)), None)

    def find_from(self, member: MemberId, theirs: str) -> Question | None:
        return next(iter(self._questions("direction = 'in' AND member = ? AND theirs = ?", member, theirs)), None)

    def lines(self, search: LogSearch) -> Sequence[Question | Happening | Visit]:
        found: list[Question | Happening | Visit] = []
        where, given = _wanted(search, ("text", "answer", "person", "project", "correction"))
        found += self._questions(f"{where} AND {_PARTS.get(search.part, 'TRUE')}", *given, limit=search.limit)
        if search.part is LogPart.ALL:
            where, given = _wanted(search, ("kind", "person", "project", "detail"))
            rows = self._db.execute(
                f"SELECT at, kind, person, project, detail FROM happenings WHERE {where} ORDER BY at DESC, number DESC LIMIT ?",
                (*given, search.limit),
            )
            found += [Happening(at, HappeningKind(kind), person, project, detail) for at, kind, person, project, detail in rows]
            where, given = _wanted(search, ("person", "chats"))
            visits = self._db.execute(f"SELECT * FROM ({VISITS}) WHERE {where} ORDER BY at DESC, id LIMIT ?", (*given, search.limit))
            found += map(visit_of, visits)
        return sorted(found, key=lambda entry: -entry.at)[: search.limit]

    def unfinished(self) -> list[Question]:
        return self._questions(f"state = 'working' OR ({_NEEDS})")

    def news(self) -> list[Question]:
        return self._questions("news = 1")

    def answered_since(self, member: MemberId, moment: float) -> int:
        question = "SELECT COUNT(*) FROM questions WHERE direction = 'in' AND state != 'refused' AND member = ? AND at > ?"
        count: int = self._db.execute(question, (member, moment)).fetchone()[0]
        return count

    def asked(self) -> dict[MemberId, int]:
        rows = self._db.execute("SELECT member, COUNT(*) FROM questions WHERE direction = 'in' GROUP BY member")
        return {MemberId(member): count for member, count in rows}

    def _questions(self, where: str, *given: str | float, limit: int = -1) -> list[Question]:
        """`where` is always written here, and never comes from outside."""
        question = f"SELECT {COLUMNS} FROM questions WHERE {where} ORDER BY at DESC, id LIMIT ?"
        return [question_of(row) for row in self._db.execute(question, (*given, limit))]


def _wanted(search: LogSearch, columns: Sequence[str]) -> tuple[str, list[str | float]]:
    conditions, given = ["TRUE"], list[str | float]()
    if search.person:
        conditions.append("person = ?")
        given.append(search.person)
    if search.before is not None:
        conditions.append("at < ?")
        given.append(search.before)
    for word in search.words.split():
        conditions.append("(" + " OR ".join(f"instr(lower({column}), ?)" for column in columns) + ")")
        given += [word.lower()] * len(columns)
    return " AND ".join(conditions), given
