import sqlite3
from typing import Final

from second_self.team.domain.models.group import Group
from second_self.team.domain.models.rule import Rule
from second_self.team.domain.ports.group_repository import GroupRepository

_COLUMNS: Final = "name, me, port, rule, a_day, longest, shares_chats"


class SqliteGroupRepository(GroupRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def load(self) -> Group | None:
        for name, me, port, rule, a_day, longest, shares_chats in self._db.execute(f"SELECT {_COLUMNS} FROM team"):
            return Group(
                name=name, me=me, port=port, rule=Rule(rule), a_day=a_day, longest=longest, shares_chats=bool(shares_chats)
            )
        return None

    def save(self, group: Group) -> None:
        with self._db:
            self._db.execute("DELETE FROM team")
            self._db.execute(
                f"INSERT INTO team ({_COLUMNS}) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (group.name, group.me, group.port, group.rule.value, group.a_day, group.longest, group.shares_chats),
            )

    def clear(self) -> None:
        with self._db:
            self._db.execute("DELETE FROM team")
