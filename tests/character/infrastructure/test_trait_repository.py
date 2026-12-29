import unittest
from contextlib import closing
from pathlib import Path

from second_self.character.domain.models.evidence import Evidence
from second_self.character.domain.models.trait import Trait
from second_self.character.infrastructure.sqlite.trait_repository import SqliteTraitRepository
from second_self.work.infrastructure.sqlite.database import connect


class TraitRepositoryTest(unittest.TestCase):
    def test_traits_are_kept_with_their_evidence(self) -> None:
        proven = Trait("a", "Prefers proven tools", (Evidence("m1", "s1", 1.0, "it is proven"),))
        tabs = Trait("b", "Likes tabs", (Evidence("m1", "s1", 1.0, "use tabs"), Evidence("m2", "s2", 2.0, "tabs!")))
        with closing(connect(Path(":memory:"))) as db:
            traits = SqliteTraitRepository(db)
            for trait in (proven, tabs):
                traits.save(trait)
            self.assertEqual(traits.all(), [proven, tabs])
            traits.save(proven.confirm())
            traits.save(tabs.reject())
            self.assertEqual(traits.all(), [proven.confirm(), tabs.reject()])
            self.assertEqual(db.execute("SELECT count(*) FROM evidence").fetchone(), (1,))
