import sqlite3

from second_self.team.domain.models.group import Group
from second_self.team.domain.models.rule import Rule
from second_self.team.domain.ports.group_repository import GroupRepository


class SqliteGroupRepository(GroupRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def load(self) -> Group | None:
        for name, me, port, rule, a_day, longest in self._db.execute("SELECT name, me, port, rule, a_day, longest FROM team"):
            return Group(name=name, me=me, port=port, rule=Rule(rule), a_day=a_day, longest=longest)
        return None

    def save(self, group: Group) -> None:
        with self._db:
            self._db.execute("DELETE FROM team")
            self._db.execute(
                "INSERT INTO team (name, me, port, rule, a_day, longest) VALUES (?, ?, ?, ?, ?, ?)",
                (group.name, group.me, group.port, group.rule.value, group.a_day, group.longest),
            )

    def clear(self) -> None:
        with self._db:
            self._db.execute("DELETE FROM team")
