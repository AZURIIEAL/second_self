import unittest
from dataclasses import replace

from second_self.character.application.errors import CharacterError
from second_self.character.application.use_cases.know_developer import KnowDeveloper
from second_self.character.application.use_cases.note_trait import NoteTrait
from second_self.character.application.use_cases.reject_trait import RejectTrait
from second_self.work.application.use_cases.find_said import FindSaid
from second_self.work.application.use_cases.sync_history import SyncHistory
from second_self.work.domain.models.choice import Choice
from tests.character.memory import MemoryTraits
from tests.work.memory import FixedHistory, MemoryTurns
from tests.work.samples import turn

PROVEN = "Prefers proven tools over new ones"
SAID = [
    turn(1, "no, lets use postgres, it is proven", session="s1"),
    turn(2, "pick teh boring proven\noption again", session="s2"),
    turn(3, "why a beta version? take the stable one", session="s3", reply="They love risk and new things"),
    replace(
        turn(4, "add a queue", session="s4"),
        choices=(Choice("Which one do you want for the queue?", ("Kafka", "Redis"), "Rabbit, it is old"),),
    ),
]


class NoteTraitTest(unittest.TestCase):
    def setUp(self) -> None:
        self.traits, turns = MemoryTraits(), MemoryTurns()
        self.note = NoteTrait(SyncHistory(FixedHistory(SAID), turns), FindSaid(turns), self.traits)
        self.know = KnowDeveloper(self.traits)

    def test_a_trait_is_earned_over_several_sessions(self) -> None:
        first = self.note.execute(PROVEN, "use postgres, it is proven")
        self.assertEqual((first.standing, self.know.execute()), ("noticed", []))
        self.note.execute("prefers proven tools, over new ones.", "PICK teh boring proven option")
        last = self.note.execute("Avoids beta versions", "take the stable one", known=first.id)
        self.assertEqual((last.standing, last.statement, last.occasions), ("earned", PROVEN, 3))
        self.assertEqual([trait.statement for trait in self.know.execute()], [PROVEN])

    def test_a_choice_they_made_counts_too(self) -> None:
        noted = self.note.execute(PROVEN, "Which one do you want for the queue? → Rabbit, it is old")
        self.assertEqual(noted.occasions, 1)
        self.note.execute(PROVEN, "Which one do you … → Rabbit, it is old")
        for quote in ("Which one do you want for the queue? → Kafka", "→ Rabbit, it is old", "Another question? → Rabbit, it is old"):
            with self.subTest(quote), self.assertRaises(CharacterError):
                self.note.execute(PROVEN, quote)

    def test_only_the_developers_own_words_count(self) -> None:
        for quote in ("I always want the newest thing", "They love risk and new things", "proven", "  "):
            with self.subTest(quote), self.assertRaises(CharacterError):
                self.note.execute("Loves new things", quote)
        self.assertEqual(self.know.execute(only_earned=False), [])

    def test_what_the_developer_rejected_is_not_learned_again(self) -> None:
        trait = self.note.execute(PROVEN, "use postgres, it is proven")
        RejectTrait(self.traits).execute(trait.id)
        for known in (None, trait.id):
            with self.assertRaises(CharacterError):
                self.note.execute(PROVEN.upper(), "take the stable one", known)
        self.assertEqual(self.know.execute(only_earned=False), [])
