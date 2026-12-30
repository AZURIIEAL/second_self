import unittest
from dataclasses import replace

from second_self.memory.application.use_cases.brief_agent import BriefAgent
from second_self.memory.application.use_cases.glance_at_work import GlanceAtWork
from second_self.memory.application.use_cases.recall_work import RecallWork
from second_self.memory.application.use_cases.search_memory import SearchMemory
from second_self.work.application.errors import WorkError
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.use_cases.list_threads import ListThreads
from second_self.work.application.use_cases.read_threads import ReadThreads
from second_self.work.application.use_cases.revisit_thread import RevisitThread
from second_self.work.application.use_cases.see_current_work import SeeCurrentWork
from second_self.work.application.use_cases.show_thread import ShowThread
from second_self.work.application.use_cases.sync_history import SyncHistory
from second_self.work.domain.models.choice import Choice
from second_self.work.domain.models.turn import Turn
from tests.work.memory import (
    FixedHistory,
    MemoryCorrections,
    MemoryMarks,
    MemoryMoves,
    MemoryRevisits,
    MemoryTurns,
)
from tests.work.samples import login, pay, turn


class MemoryUseCasesTest(unittest.TestCase):
    """Login was done first and long ago. Payments is what is being worked on now."""

    def remember(self, turns: list[Turn]) -> None:
        store, self.revisits = MemoryTurns(), MemoryRevisits()
        sync = SyncHistory(FixedHistory(turns), store)
        pictures = PictureReader(store, MemoryCorrections(), MemoryMarks(), MemoryMoves(), self.revisits)
        show = ShowThread(pictures)
        self.brief = BriefAgent(sync, SeeCurrentWork(pictures), ListThreads(pictures), show)
        self.glance = GlanceAtWork(sync, SeeCurrentWork(pictures), ListThreads(pictures), show)
        self.search = SearchMemory(sync, ReadThreads(pictures))
        self.recall = RecallWork(sync, show, RevisitThread(pictures, self.revisits, lambda: turns[-1].at + 1))

    def setUp(self) -> None:
        why = "The cookie expired, because its age was set in minutes and not in seconds."
        self.remember([replace(login(1), outcome=why), login(2, commits=1), *(pay(n) for n in range(3, 160))])

    def test_a_new_agent_knows_the_current_work_without_a_sync(self) -> None:
        told = self.brief.execute().current
        self.assertEqual((told.work.id, told.work.messages), ("t3", 157))
        self.assertEqual([excerpt.id for excerpt in told.excerpts], ["t3", "t157", "t158", "t159"])
        self.assertEqual(told.left_out, 153)
        self.assertEqual(told.edited, ("d:/app/stripe.py", "d:/app/payments.py"))

    def test_a_glance_tells_the_current_work_and_the_last_in_the_folder(self) -> None:
        glance = self.glance.execute("D:\\App")
        self.assertEqual((glance.current.id, glance.here and glance.here.id, glance.active), ("t3", "t1", ()))
        self.assertTrue(glance.last_asked and glance.last_result)
        self.assertIsNone(self.glance.execute("D:\\Elsewhere").here)

    def test_a_glance_tells_only_the_last_decision_of_the_current_work(self) -> None:
        old, new = (Choice(f"{name}?", ("Yes", "No"), "Yes") for name in ("Old", "New"))
        self.remember([replace(login(1), choices=(old,)), replace(pay(2), choices=(old, new)), pay(3)])
        self.assertEqual(self.glance.execute("D:\\App").last_decided, "New? → Yes (instead of: No)")

    def test_old_work_is_only_counted_unless_the_agent_is_there(self) -> None:
        briefing = self.brief.execute()
        self.assertEqual((briefing.active, briefing.recent, briefing.here, briefing.archived), ((), (), (), 1))
        self.assertEqual([work.id for work in self.brief.execute(folder="D:\\App\\src").here], ["t1"])
        self.assertEqual(self.brief.execute(folder="D:\\Elsewhere").here, ())

    def test_work_in_a_folder_of_projects_is_not_work_in_each_project(self) -> None:
        above = turn(1, "which of my projects is the biggest one by far", session="s0", project="d:", reply="App")
        self.remember([above, login(2), *(pay(n) for n in range(3, 160))])
        self.assertEqual([work.id for work in self.brief.execute(folder="D:\\App").here], ["t2"])

    def test_old_work_is_found_with_the_reason(self) -> None:
        found = self.search.execute("why did teh cookie expire?")[0]
        self.assertEqual((found.work.id, found.work.layer), ("t1", "archive"))
        self.assertIn("minutes and not in seconds", found.excerpts[0].outcome)
        self.assertEqual(self.search.execute("cookie", project="other"), [])

    def test_decisions_are_told_with_what_was_turned_down(self) -> None:
        choice = Choice("Where do sessions live?", ("Redis", "Cookies"), "Cookies")
        self.remember([replace(login(1), choices=(choice,)), pay(2)])
        told = "Where do sessions live? → Cookies (instead of: Redis)"
        self.assertEqual(self.recall.execute("t1").excerpts[0].decided, (told,))
        self.assertEqual(self.search.execute("where do sessions live")[0].excerpts[0].decided, (told,))

    def test_recalling_makes_it_fresh_again(self) -> None:
        told = self.recall.execute("t1")
        self.assertEqual([excerpt.id for excerpt in told.excerpts], ["t1", "t2"])
        self.assertEqual(self.recall.execute("t1").work.layer, "active")
        self.assertEqual(len(self.revisits.all()), 2)
        with self.assertRaises(WorkError):
            self.recall.execute("nope")

    def test_a_long_story_is_told_within_bounds(self) -> None:
        long = [turn(n, f"question {n} " + "why " * 200, session="s1", reply="because " * 800) for n in range(1, 120)]
        self.remember([replace(long[0], text="the start of it all"), *long[1:]])
        told = self.recall.execute("t50")
        asked_for = next(excerpt for excerpt in told.excerpts if excerpt.id == "t50")
        self.assertGreater(len(asked_for.outcome), 5000)
        self.assertLess(sum(len(e.asked) + len(e.outcome) for e in told.excerpts), 30_000)
        self.assertEqual(len(told.excerpts) + told.left_out, 119)

    def test_a_question_about_the_past_does_not_answer_itself(self) -> None:
        asked = "why did the cookie expire?"
        questions = [turn(4, asked, session="s2"), turn(5, asked, session="s3", reply="Age", only_memory=True)]
        self.remember([pay(1), pay(2), login(3), *questions])  # and those two are not in the answer
        self.assertEqual([found.work.id for found in self.search.execute(asked)], ["t3"])
        self.assertEqual(self.brief.execute().current.work.id, "t3")
