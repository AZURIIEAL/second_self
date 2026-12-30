import json
import sqlite3
from typing import Final

from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.rule import Rule
from second_self.team.domain.ports.member_repository import MemberRepository

_COLUMNS: Final = "id, name, computer, address, port, key, joined_at, seen_at, let_in, invited_by, projects, rule"


class SqliteMemberRepository(MemberRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def all(self) -> list[Member]:
        return self._select("TRUE")

    def find(self, id: MemberId) -> Member | None:
        return next(iter(self._select("id = ?", id)), None)

    def add(self, member: Member) -> None:
        with self._db:
            self._db.execute(
                f"INSERT INTO members ({_COLUMNS}) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    member.id, member.name, member.computer, member.address, member.port, member.key, member.joined_at,
                    member.seen_at, member.let_in, member.invited_by, json.dumps(member.projects), member.rule.value,
                ),
            )  # fmt: skip

    def refresh(self, member: Member) -> None:
        with self._db:
            self._db.execute(
                "UPDATE members SET computer = ?, address = ?, port = ?, seen_at = ?, projects = ?, rule = ? WHERE id = ?",
                (
                    member.computer, member.address, member.port, member.seen_at, json.dumps(member.projects),
                    member.rule.value, member.id,
                ),
            )  # fmt: skip

    def let_in(self, id: MemberId) -> None:
        with self._db:
            self._db.execute("UPDATE members SET let_in = 1 WHERE id = ?", (id,))

    def remove(self, id: MemberId) -> None:
        with self._db:
            self._db.execute("DELETE FROM members WHERE id = ?", (id,))

    def _select(self, where: str, *given: str) -> list[Member]:
        """`where` is always written here, and never comes from outside."""
        rows = self._db.execute(f"SELECT {_COLUMNS} FROM members WHERE {where} ORDER BY joined_at, id", given)
        return [
            Member(
                id=MemberId(id), name=name, computer=computer, address=address, port=port, key=key, joined_at=joined_at,
                seen_at=seen_at, let_in=bool(let_in), invited_by=invited_by, projects=_names(projects), rule=Rule(rule),
            )
            for id, name, computer, address, port, key, joined_at, seen_at, let_in, invited_by, projects, rule in rows
        ]  # fmt: skip


def _names(projects: str) -> tuple[str, ...]:
    names: list[str] = json.loads(projects)
    return tuple(names)
