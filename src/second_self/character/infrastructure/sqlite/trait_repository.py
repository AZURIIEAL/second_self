import sqlite3
from collections import defaultdict

from second_self.character.domain.models.evidence import Evidence
from second_self.character.domain.models.trait import Trait
from second_self.character.domain.ports.trait_repository import TraitRepository


class SqliteTraitRepository(TraitRepository):
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = connection

    def save(self, trait: Trait) -> None:
        with self._db:
            self._db.execute(
                "INSERT INTO traits (id, statement, confirmed, rejected) VALUES (?, ?, ?, ?) ON CONFLICT (id) DO UPDATE"
                " SET statement = excluded.statement, confirmed = excluded.confirmed, rejected = excluded.rejected",
                (trait.id, trait.statement, trait.confirmed, trait.rejected),
            )
            self._db.execute("DELETE FROM evidence WHERE trait = ?", (trait.id,))
            self._db.executemany(
                "INSERT INTO evidence (trait, message, session, at, quote) VALUES (?, ?, ?, ?, ?)",
                [(trait.id, e.message, e.session, e.at, e.quote) for e in trait.evidence],
            )

    def all(self) -> list[Trait]:
        evidence: dict[str, list[Evidence]] = defaultdict(list)
        for trait, *values in self._db.execute("SELECT trait, message, session, at, quote FROM evidence ORDER BY at"):
            evidence[trait].append(Evidence(*values))
        rows = self._db.execute("SELECT id, statement, confirmed, rejected FROM traits ORDER BY rowid")
        return [Trait(row[0], row[1], tuple(evidence[row[0]]), bool(row[2]), bool(row[3])) for row in rows]
