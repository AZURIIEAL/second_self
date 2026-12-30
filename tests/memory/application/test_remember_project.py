import unittest

from second_self.memory.application.dto.project_memory import ProjectMemory
from second_self.memory.application.use_cases.remember_project import RememberProject
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.use_cases.read_project import ReadProject
from second_self.work.application.use_cases.sync_history import SyncHistory
from second_self.work.domain.models.turn import Turn
from tests.work.memory import FixedHistory, MemoryCorrections, MemoryMarks, MemoryMoves, MemoryRevisits, MemorySavePoints, MemoryTurns
from tests.work.samples import turn

LONG = "I am building a profile page. How does the login work, how do I find out who is looking, and is anything unfinished?"


class RememberProjectTest(unittest.TestCase):
    def remember(self, question: str, turns: list[Turn], project: str = "d:/shop") -> ProjectMemory:
        store = MemoryTurns()
        pictures = PictureReader(store, MemoryCorrections(), MemoryMarks(), MemoryMoves(), MemoryRevisits(), MemorySavePoints())
        return RememberProject(SyncHistory(FixedHistory(turns), store), ReadProject(pictures)).execute(question, project)

    def test_a_long_question_finds_what_a_small_project_remembers(self) -> None:
        memory = self.remember(LONG, [
            turn(1, "log people in without a password", ["d:/shop/login.py"], project="d:/shop", reply="`login()` mails a code."),
            turn(2, "can someone try all codes", ["d:/shop/login.py"], project="d:/shop", reply="Yes, a limit for the login is left for later."),
        ])  # fmt: skip
        told = " ".join(excerpt.outcome for work in memory.found for excerpt in work.excerpts)
        self.assertIn("left for later", told)
        self.assertIn("mails a code", told)

    def test_what_was_done_last_is_told_even_when_it_has_nothing_in_common(self) -> None:
        memory = self.remember("zebra", [turn(1, "add discounts", ["d:/shop/a.py"], project="d:/shop", reply="Only the outline is there.")])
        self.assertEqual(memory.found, ())
        self.assertEqual([excerpt.outcome for work in memory.latest for excerpt in work.excerpts], ["Only the outline is there."])

    def test_nothing_is_told_twice(self) -> None:
        memory = self.remember("discounts", [turn(1, "add discounts", ["d:/shop/a.py"], project="d:/shop", reply="Done.")])
        self.assertEqual([len(work.excerpts) for work in memory.found], [1])
        self.assertEqual([work.excerpts for work in memory.latest], [()])

    def test_a_project_nothing_was_said_in(self) -> None:
        self.assertEqual(self.remember("login", [turn(1, "add discounts", project="d:/other")]), ProjectMemory((), ()))
        self.assertEqual(self.remember("login", []), ProjectMemory((), ()))
