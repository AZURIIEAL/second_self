import unittest

from second_self.work.application.errors import NothingRemembered, WorkError
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.use_cases.finish_thread import FinishThread
from second_self.work.application.use_cases.list_threads import ListThreads
from second_self.work.application.use_cases.merge_threads import MergeThreads
from second_self.work.application.use_cases.move_message import MoveMessage
from second_self.work.application.use_cases.pin_thread import PinThread
from second_self.work.application.use_cases.relocate_project import RelocateProject
from second_self.work.application.use_cases.rename_thread import RenameThread
from second_self.work.application.use_cases.revisit_thread import RevisitThread
from second_self.work.application.use_cases.see_agents import SeeAgents
from second_self.work.application.use_cases.see_current_work import SeeCurrentWork
from second_self.work.application.use_cases.see_ties import SeeTies
from second_self.work.application.use_cases.show_thread import ShowThread
from second_self.work.application.use_cases.sync_history import SyncHistory
from second_self.work.domain.models.ids import SessionId
from second_self.work.domain.models.running_agent import RunningAgent
from tests.work.memory import (
    FixedAgents,
    FixedHistory,
    MemoryCorrections,
    MemoryMarks,
    MemoryMoves,
    MemoryRevisits,
    MemorySavePoints,
    MemoryTurns,
)
from tests.work.samples import PAY, login, pay, turn


class UseCasesTest(unittest.TestCase):
    """Two threads to work with: t1 and t2 are about login, t3 and t4 about payments."""

    def setUp(self) -> None:
        self.turns = MemoryTurns([login(1), login(2), pay(3), pay(4)])
        self.corrections, self.marks, self.moves = MemoryCorrections(), MemoryMarks(), MemoryMoves()
        self.revisits = MemoryRevisits()
        self.pictures = PictureReader(self.turns, self.corrections, self.marks, self.moves, self.revisits, MemorySavePoints())
        self.show = ShowThread(self.pictures)

    def merge(self, thread: str, into: str) -> None:
        MergeThreads(self.pictures, self.corrections, lambda: 5.0).execute(thread, into)

    def test_syncing_twice_adds_nothing_new(self) -> None:
        history = FixedHistory([login(1), login(5)])
        sync = SyncHistory(history, self.turns)
        self.assertEqual((sync.execute(), sync.execute()), (1, 0))
        self.assertTrue(history.confirmed)

    def test_current_work(self) -> None:
        work = SeeCurrentWork(self.pictures).execute()
        self.assertEqual((work.current.id, work.current.warmth, work.current.messages), ("t3", 1.0, 2))
        self.assertEqual([project.path for project in work.projects], ["d:/app"])
        self.assertEqual(len(work.active) + len(work.recent) + work.archived, 2)

    def test_agents_are_shown_on_the_work_they_do(self) -> None:
        def agent(session: str, working: bool, since: float) -> RunningAgent:
            return RunningAgent(SessionId(session), "D:\\New", working, since, "Reading", ())

        agents = FixedAgents(agent("s1", False, 5.0), agent("s9", True, 1.0))
        new, known = SeeAgents(agents, self.pictures).execute()
        self.assertEqual((new.session, new.project, new.asked, new.thread), ("s9", "d:/new", "", None))
        self.assertEqual((known.project, known.asked, known.thread), ("d:/app", PAY, "t3"))
        nothing = PictureReader(MemoryTurns(), self.corrections, self.marks, self.moves, self.revisits, MemorySavePoints())
        self.assertEqual([seen.thread for seen in SeeAgents(agents, nothing).execute()], [None, None])

    def test_asking_about_work_is_not_work(self) -> None:
        question = "so tell me what is it that I was working on the last time that I was here"
        self.turns.save([turn(5, question, session="s2", reply="Payments", only_memory=True), turn(6, question, session="s3")])
        self.assertEqual(SeeCurrentWork(self.pictures).execute().current.id, "t3")

    def test_looking_back_makes_old_work_fresh_again(self) -> None:
        self.turns.save([pay(n) for n in range(5, 60)])
        before = self.show.execute("t1").thread.warmth
        RevisitThread(self.pictures, self.revisits, lambda: 59 * 60.0 + 1).execute("t1")
        after = self.show.execute("t1").thread
        self.assertGreater(after.warmth, 2 * before)
        self.assertLess(after.warmth, 1)

    def test_nothing_can_be_seen_before_the_first_sync(self) -> None:
        empty = PictureReader(MemoryTurns(), self.corrections, self.marks, self.moves, self.revisits, MemorySavePoints())
        with self.assertRaises(NothingRemembered):
            SeeCurrentWork(empty).execute()

    def test_work_that_used_the_same_files_is_tied(self) -> None:
        self.assertEqual(SeeTies(self.pictures).execute().ties, ())  # login and payments share nothing
        self.turns.save([turn(5, "write the notes for the release of next month", ["d:/app/notes.md", "d:/app/login.py"], session="s2")])
        found = SeeTies(self.pictures).execute()
        self.assertEqual([(tie.one, tie.other, tie.files) for tie in found.ties], [("t1", "t5", ("d:/app/login.py",))])
        self.assertEqual([(file.path, set(file.threads)) for file in found.files], [("d:/app/login.py", {"t1", "t5"})])

    def test_finished_work_moves_to_the_archive(self) -> None:
        FinishThread(self.pictures, self.marks, lambda: 1000.0).execute("t1")
        self.assertEqual([thread.id for thread in ListThreads(self.pictures).execute()], ["t3"])
        self.assertEqual([thread.id for thread in ListThreads(self.pictures).execute(with_archive=True)], ["t3", "t1"])

    def test_a_message_can_move_or_open_new_work(self) -> None:
        move = MoveMessage(self.pictures, self.corrections, lambda: 5.0)
        move.execute("t2", "t3")
        self.assertEqual([exchange.id for exchange in self.show.execute("t3").exchanges], ["t2", "t3", "t4"])
        move.execute("t2", None)
        self.assertEqual([exchange.id for exchange in self.show.execute("t2").exchanges], ["t2"])

    def test_ids_and_marks_follow_merged_work(self) -> None:
        RenameThread(self.pictures, self.marks).execute("t3", "Payments")
        self.merge("t3", "t1")
        for old_id in ("t3", "t4"):
            self.assertEqual((self.show.execute(old_id).thread.id, self.show.execute(old_id).thread.name), ("t1", "Payments"))

    def test_pinning_merged_work_keeps_its_name(self) -> None:
        RenameThread(self.pictures, self.marks).execute("t3", "Payments")
        self.merge("t3", "t1")
        pin = PinThread(self.pictures, self.marks)
        for pinned in (True, False):
            pin.execute("t1", pinned)
            thread = self.show.execute("t1").thread
            self.assertEqual((thread.name, thread.pinned), ("Payments", pinned))

    def test_a_renamed_project_keeps_its_past(self) -> None:
        RelocateProject(self.moves).execute("D:\\App", "/d/shop/")
        self.assertEqual(self.show.execute("t1").thread.project, "d:/shop")

    def test_an_unclear_id_is_refused(self) -> None:
        for start, said in (("nope", "No thread starts with 'nope'."), ("t", "More than one thread starts with 't'.")):
            with self.assertRaises(WorkError) as refused:
                self.show.execute(start)
            self.assertEqual(str(refused.exception), said)
