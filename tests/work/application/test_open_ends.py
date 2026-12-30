import unittest
from dataclasses import replace

from second_self.work.application.dto.own_commit import OwnCommit
from second_self.work.application.picture_reader import PictureReader
from second_self.work.application.use_cases.list_threads import ListThreads
from second_self.work.application.use_cases.notice_saves import NoticeSaves
from second_self.work.application.use_cases.see_open_ends import SeeOpenEnds
from second_self.work.application.use_cases.see_own_commits import SeeOwnCommits
from second_self.work.application.use_cases.settle_question import SettleQuestion
from second_self.work.domain.models.changed_file import ChangedFile
from second_self.work.domain.models.commit import Commit
from second_self.work.domain.models.ids import SessionId
from second_self.work.domain.models.running_agent import RunningAgent
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.models.working_tree import WorkingTree
from tests.work.memory import (
    FixedAgents,
    FixedCommits,
    FixedTrees,
    MemoryCorrections,
    MemoryMarks,
    MemoryMoves,
    MemoryRevisits,
    MemorySavePoints,
    MemorySettled,
    MemoryTurns,
)
from tests.work.samples import login, pay

ASKED = "It works now. Shall I add a logout button?"
SAVING = "It works now. Want me to commit it?"
CLEAN = WorkingTree()


class OpenEndsTest(unittest.TestCase):
    """The login was built in one session and payments in another, both in d:/app."""

    def setUp(self) -> None:
        self.settled, self.saves = MemorySettled(), MemorySavePoints()
        self.remember(replace(login(1), outcome=ASKED), pay(2, session="s2"))

    def remember(self, *turns: Turn) -> None:
        self.pictures = PictureReader(
            MemoryTurns(turns), MemoryCorrections(), MemoryMarks(), MemoryMoves(), MemoryRevisits(), self.saves
        )

    def seen(self, tree: WorkingTree = CLEAN, *agents: RunningAgent, folder: str | None = None) -> list[tuple[str, float]]:
        see = SeeOpenEnds(self.pictures, FixedTrees({"d:/app": tree}), FixedAgents(*agents), self.settled)
        return [(end.kind, end.at) for end in see.execute(folder)]

    def test_a_question_without_an_answer_is_left_open(self) -> None:
        self.assertEqual(self.seen(), [("question", 60.0)])
        self.assertEqual(self.seen(folder="D:\\App\\src"), [("question", 60.0)])
        self.assertEqual(self.seen(folder="D:\\Other"), [])

    def test_going_on_with_the_work_answers_it(self) -> None:
        self.remember(replace(login(1), outcome=ASKED), login(2, session="s2"))
        self.assertEqual(self.seen(), [])

    def test_a_session_that_is_still_open_has_left_nothing_behind(self) -> None:
        self.assertEqual(self.seen(CLEAN, RunningAgent(SessionId("s1"), "d:/app", False, 0.0, "", ())), [])

    def test_shall_i_commit_needs_no_answer_once_all_is_committed(self) -> None:
        self.remember(replace(login(1), outcome=SAVING))
        self.assertEqual(self.seen(CLEAN), [])
        old = WorkingTree((ChangedFile("d:/app/notes.md", 5.0),))
        self.assertEqual(self.seen(old), [("question", 60.0)])

    def test_the_developer_can_settle_it_and_change_their_mind(self) -> None:
        settle = SettleQuestion(self.pictures, self.settled)
        settle.execute("t1", settled=True)
        self.assertEqual(self.seen(), [])
        settle.execute("t1", settled=False)
        self.assertEqual(self.seen(), [("question", 60.0)])

    def test_changes_are_told_with_the_ones_made_by_hand(self) -> None:
        files = (ChangedFile("d:/app/login.py", 70.0), ChangedFile("d:/app/notes.md", 5000.0), ChangedFile("d:/app/old.py", None))
        see = SeeOpenEnds(self.pictures, FixedTrees({"d:/app": WorkingTree(files)}), FixedAgents(), self.settled)
        changes = see.execute()[0]
        self.assertEqual((changes.kind, changes.at), ("changes", 5000.0))
        self.assertEqual((changes.files, changes.by_hand), (("notes.md", "login.py", "old.py"), ("notes.md",)))

    def test_what_was_lying_there_before_is_nobodys_loose_end(self) -> None:
        self.assertEqual(self.seen(WorkingTree((ChangedFile("d:/app/old.py", 5.0),))), [("question", 60.0)])

    def test_tests_that_pass_again_are_no_worry(self) -> None:
        self.remember(login(1, tests_failing=True), pay(2, session="s2"))
        self.assertEqual(self.seen(), [("tests", 60.0)])
        self.remember(login(1, tests_failing=True), pay(2, session="s2", tests_failing=False))
        self.assertEqual(self.seen(), [])

    def unfinished(self) -> list[str]:
        return [thread.id for thread in ListThreads(self.pictures).execute(with_archive=True) if thread.unfinished]

    def test_what_was_committed_some_other_way_is_finished(self) -> None:
        self.assertEqual(self.unfinished(), ["t2", "t1"])
        for tree, left in ((WorkingTree((ChangedFile("d:/app/a.py", 1.0),)), ["t2", "t1"]), (CLEAN, [])):
            NoticeSaves(self.pictures, FixedTrees({"d:/app": tree}), self.saves, lambda: 200.0).execute()
            self.assertEqual(self.unfinished(), left)

    def test_what_changes_later_is_unfinished_again(self) -> None:
        NoticeSaves(self.pictures, FixedTrees({"d:/app": CLEAN}), self.saves, lambda: 200.0).execute()
        self.remember(login(1), replace(pay(2), until=250.0), login(5))
        self.assertEqual(self.unfinished(), ["t1", "t2"])

    def test_a_project_that_cannot_be_read_stays_as_it_was(self) -> None:
        NoticeSaves(self.pictures, FixedTrees({}), self.saves, lambda: 200.0).execute()
        self.assertEqual(self.unfinished(), ["t2", "t1"])

    def test_commits_without_an_agent_are_the_developers_own(self) -> None:
        commits = FixedCommits({"d:/app": [Commit(65.0, "By the agent"), Commit(5000.0, "By me"), Commit(9000.0, "Later")]})
        see = SeeOwnCommits(self.pictures, commits)
        self.assertEqual(see.execute(), [OwnCommit("d:/app", 9000.0, "Later"), OwnCommit("d:/app", 5000.0, "By me")])
        self.assertEqual(see.execute("d:/other"), [])
        self.assertEqual(commits.asked, {"d:/app": 60.0})


if __name__ == "__main__":
    unittest.main()
