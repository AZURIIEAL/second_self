import json
import sqlite3
from typing import Final

from second_self.team.domain.models.ids import MemberId, VisitId
from second_self.team.domain.models.visit import Visit
from second_self.team.domain.ports.visit_repository import VisitRepository

VISITS: Final = """
    SELECT id, member, person, at, seen_at, reading,
        (SELECT json_group_array(chat) FROM (SELECT chat FROM opened WHERE visit = visits.id ORDER BY number)) AS chats
    FROM visits
"""


class SqliteVisitRepository(VisitRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def latest(self, member: MemberId) -> Visit | None:
        rows = self._db.execute(f"{VISITS} WHERE member = ? ORDER BY seen_at DESC LIMIT 1", (member,))
        return next(map(visit_of, rows), None)

    def keep(self, visit: Visit) -> None:
        """Their page asks for several things at once, so what another one wrote down meanwhile has to stay."""
        with self._db:
            self._db.execute(
                "INSERT INTO visits (id, member, person, at, seen_at, reading) VALUES (?, ?, ?, ?, ?, ?)"
                " ON CONFLICT(id) DO UPDATE SET seen_at = max(seen_at, excluded.seen_at), reading = excluded.reading",
                (visit.id, visit.member, visit.person, visit.at, visit.seen_at, visit.reading),
            )
            self._db.executemany(
                "INSERT OR IGNORE INTO opened (visit, chat) VALUES (?, ?)", [(visit.id, chat) for chat in visit.chats]
            )


def visit_of(row: tuple[str, str, str, float, float, int, str]) -> Visit:
    id, member, person, at, seen_at, reading, chats = row
    opened: list[str] = json.loads(chats)
    return Visit(
        id=VisitId(id), member=MemberId(member), person=person, at=at, seen_at=seen_at, reading=bool(reading), chats=tuple(opened)
    )
