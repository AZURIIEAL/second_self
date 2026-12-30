import os
import unittest
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import closing

from second_self.team.application.dto.log_line import LogLine
from second_self.team.application.errors import TeamError
from second_self.team.application.under_way import UnderWay
from second_self.team.domain.models.answer import Answer
from second_self.team.domain.models.ids import QuestionId
from second_self.work.infrastructure.sqlite.database import connect
from tests.team.computer import Computer, join, on_this_computer, start_group
from tests.work.samples import login, pay, turn

CV = turn(5, "put my salary of 1234 in the letter", ["d:/cv/letter.md"], project="d:/cv", reply="The letter names the salary")


class AskingTest(unittest.TestCase):
    """Abe has the memory. Sam's agent asks."""

    def setUp(self) -> None:
        on_this_computer(self)
        self.abe = Computer(self, [login(1), pay(2), CV])
        self.sam = Computer(self, [turn(1, "a profile page", project="d:/site", reply="Made")])
        start_group(self.abe)
        join(self.abe, self.sam, "Sam")
        self.pool = ThreadPoolExecutor(4)
        self.addCleanup(self.pool.shutdown)

    def ask_and_wait(self) -> Future[LogLine]:
        """Sam asks, and Abe's agent does not finish until a test lets it."""
        self.abe.agent.wait = True
        self.abe.agent.asked.clear()
        asked = self.pool.submit(self.sam.ask, "Abe")
        self.assertTrue(self.abe.agent.asked.wait(5))
        self.assertTrue(self.abe.agent.readings[-1].begun.wait(5))
        return asked

    def test_an_answer_and_what_both_sides_write_down(self) -> None:
        told = self.sam.ask("abe", "APP", "How does the login session work?")
        self.assertEqual((told.state, told.answer, told.looked), ("answered", "Use `login()`.", ("login.py",)))
        (here,), (there,) = self.abe.questions(), self.sam.questions()
        self.assertEqual((here.direction, here.person, here.project, here.question), ("in", "Sam", "d:/app", there.question))
        self.assertEqual((there.direction, there.person, there.project, there.tokens), ("out", "Abe", "APP", 0))
        self.assertEqual((here.answer, here.tokens, here.doing), ("Use `login()`.", 900, ""))

    def test_the_agent_gets_the_memory_of_that_project_only(self) -> None:
        self.sam.ask("Abe", question="login session cookie salary letter")
        (task,) = self.abe.agent.tasks
        self.assertIn("Login session cookie fixed", task.memory)
        self.assertNotIn("salary", task.memory)
        self.assertNotIn("cv", task.memory)
        self.assertEqual((task.project, task.asked_by, task.developer, task.version), ("app", "Sam", "Abe", ""))
        self.assertFalse(os.path.exists(task.folder))

    def test_what_the_answer_rests_on_is_linked_here_and_not_told_there(self) -> None:
        self.abe.agent.answer = Answer("So.", True, ("t1", "nonsense"), 5)
        told = self.sam.ask("Abe", question="login session")
        (here,) = self.abe.questions()
        self.assertEqual(here.thread, "t1")
        self.assertTrue(here.looked[-1].startswith("Memory: fix the login form"))
        self.assertEqual(told.looked, ("what their agent remembers about this project", "login.py"))

    def test_a_locked_project_sounds_like_one_that_does_not_exist(self) -> None:
        self.abe.lock("d:/cv")
        locked, unknown = self.sam.ask("Abe", "cv"), self.sam.ask("Abe", "nothing")
        self.assertEqual((locked.state, unknown.state), ("refused", "refused"))
        self.assertEqual(locked.answer.replace('"cv"', "X"), unknown.answer.replace('"nothing"', "X"))
        self.assertIn("Open are: app.", locked.answer)
        self.assertEqual([(line.project, line.why) for line in self.abe.questions()], [("nothing", "unknown"), ("d:/cv", "locked")])
        self.assertEqual(self.abe.agent.tasks, [])

    def test_locked_projects_are_not_named_to_anybody(self) -> None:
        self.sam.greet_everybody()
        self.assertEqual(self.sam.person("Abe").projects, ("cv", "app"))
        self.abe.lock("d:/cv")
        self.sam.greet_everybody()
        self.assertEqual(self.sam.person("Abe").projects, ("app",))
        self.abe.lock("d:/cv", locked=False)
        self.sam.greet_everybody()
        self.assertEqual(self.sam.person("Abe").projects, ("cv", "app"))
        self.assertEqual([kind for kind in self.abe.happened() if "lock" in kind], ["locked", "unlocked"])

    def test_locking_cuts_off_an_answer(self) -> None:
        asked = self.ask_and_wait()
        self.assertEqual([line.doing for line in self.abe.see().busy], ["Reading login.py"])
        self.abe.lock("d:/app")
        self.assertEqual((asked.result(5).state, asked.result().answer), ("stopped", ""))
        self.assertEqual([(line.state, line.answer) for line in self.abe.questions()], [("stopped", "")])

    def test_a_lock_that_another_program_gave_counts_too(self) -> None:
        asked = self.ask_and_wait()
        with self.abe.team() as team:
            team.lock._under_way = UnderWay()  # it knows nothing about this answer
            team.lock.execute("d:/app", locked=True)
        self.abe.agent.readings[-1].go_on.set()
        self.assertEqual(asked.result(5).state, "stopped")

    def test_a_rule_that_changes_meanwhile_counts_too(self) -> None:
        for rule, state in (("ask", "waiting"), ("off", "stopped")):
            with self.subTest(rule):
                asked = self.ask_and_wait()
                with self.abe.team() as team:
                    team.rules._under_way = UnderWay()  # another program, that knows nothing about this answer
                    team.rules.execute(rule)
                self.abe.agent.readings[-1].go_on.set()
                self.assertEqual((asked.result(5).state, asked.result().answer), (state, ""))

    def test_leaving_the_group_ends_an_answer(self) -> None:
        asked = self.ask_and_wait()
        with self.abe.team() as team:
            team.leave.execute()
        self.assertEqual(asked.result(5).state, "stopped")

    def test_the_developer_stops_it(self) -> None:
        asked = self.ask_and_wait()
        with self.abe.team() as team:
            team.stop.execute(self.abe.see().busy[0].id)
        self.assertEqual(asked.result(5).state, "stopped")
        with self.assertRaisesRegex(TeamError, "over already"), self.abe.team() as team:
            team.stop.execute(self.abe.questions()[0].id)

    def test_whoever_is_removed_gets_nothing_not_even_what_was_under_way(self) -> None:
        asked = self.ask_and_wait()
        with self.abe.team() as team:
            team.judge.remove(self.abe.person("Sam").id)
        self.assertEqual(asked.result(5).state, "stopped")
        self.assertEqual(self.sam.see().people, ())  # they were told
        self.assertEqual(self.sam.happened()[-1], "removed you")
        with self.assertRaisesRegex(TeamError, "no one person called Abe"):
            self.sam.ask("Abe")

    def test_there_is_a_limit_for_a_day_and_for_the_moment(self) -> None:
        with self.abe.team() as team:
            team.rules.limit(3, 60)
        waiting = [self.ask_and_wait(), self.ask_and_wait()]
        self.assertIn("busy", self.sam.ask("Abe").answer)
        for reading in self.abe.agent.readings:
            reading.go_on.set()
        self.assertEqual([one.result(5).state for one in waiting], ["answered", "answered"])
        self.abe.agent.wait = False
        self.assertEqual(self.sam.ask("Abe").state, "answered")
        last = self.sam.ask("Abe")
        self.assertEqual((last.state, self.abe.questions()[0].why), ("refused", "limit"))
        self.assertIn("3 questions in one day", last.answer)

    def test_nobody_is_answered_when_the_developer_says_so(self) -> None:
        asked = self.ask_and_wait()
        with self.abe.team() as team:
            team.rules.execute("off")
        self.assertEqual(asked.result(5).state, "stopped")
        self.assertIn("Abe lets nobody be answered", self.sam.ask("Abe").answer)
        self.assertIn("Abe lets nobody be answered", self.sam.ask("Abe", "nothing").answer)

    def test_the_developer_is_asked_first(self) -> None:
        with self.abe.team() as team:
            team.rules.execute("ask")
        told = self.sam.ask("Abe")
        self.assertEqual((told.state, told.answer), ("waiting", ""))
        self.assertEqual(self.abe.see().waiting, 1)
        prepared, self.abe.agent.answer = self.abe.questions()[0], Answer("I found the key to the safe, but not that.", False, (), 5)
        self.assertEqual(self.sam.ask("Abe").answer, "")  # what it is not sure about does not go out either
        with self.abe.team() as team:
            team.decide.send(prepared.id, "Use `login()`.")
        self.sam.greet_everybody()
        there, here = self.sam.questions()[1], self.abe.questions()[1]
        self.assertEqual((there.state, there.answer), ("answered", "Use `login()`."))
        self.assertEqual((here.state, here.by_hand, self.abe.see().waiting), ("answered", False, 1))

    def test_the_developer_answers_what_the_agent_could_not(self) -> None:
        self.abe.agent.answer = Answer("I found nothing about refunds.", False, (), 5)
        told = self.sam.ask("Abe", question="Can I refund?")
        self.assertEqual((told.state, told.answer), ("waiting", "I found nothing about refunds."))
        with self.abe.team() as team:
            team.decide.send(self.abe.questions()[0].id, "Yes. The password = hunter2")
            with self.assertRaisesRegex(TeamError, "has an answer already"):
                team.decide.send(self.abe.questions()[0].id, "No.")
        with self.sam.team() as team:
            view = team.colleagues.execute()
            self.assertEqual([line.answer for line in view.news], ["Yes. The password = [secret removed]"])
            self.assertEqual(team.colleagues.execute().news, ())  # it is told once
        (here,) = self.abe.questions()
        self.assertEqual((here.by_hand, here.answer), (True, "Yes. The password = [secret removed]"))

    def test_the_developer_does_not_want_to_answer(self) -> None:
        self.abe.agent.answer = Answer("No idea.", False, (), 5)
        self.sam.ask("Abe")
        with self.abe.team() as team:
            team.decide.decline(self.abe.questions()[0].id)
        self.sam.greet_everybody()
        self.assertEqual((self.sam.questions()[0].state, self.abe.questions()[0].why), ("refused", "declined"))

    def test_an_answer_that_was_wrong(self) -> None:
        self.sam.ask("Abe")
        with self.abe.team() as team:
            team.decide.correct(self.abe.questions()[0].id, "Not `login()`, but `enter()`.")
        self.sam.greet_everybody()
        (there,) = self.sam.questions()
        self.assertEqual((there.answer, there.correction), ("Use `login()`.", "Not `login()`, but `enter()`."))

    def test_keys_are_taken_out_and_counted(self) -> None:
        self.abe.agent.answer = Answer("Set API_KEY=abc123def and go.", True, (), 5)
        self.assertEqual(self.sam.ask("Abe").answer, "Set API_KEY=[secret removed] and go.")
        self.assertEqual(self.abe.questions()[0].held, 1)
        self.sam.ask("Abe", question="my token is sk-abcdefghijklmnopqrstuv, does it work?")
        self.assertNotIn("sk-abc", self.sam.questions()[0].question + self.abe.questions()[0].question)

    def test_what_went_wrong_here_stays_here(self) -> None:
        self.abe.agent.answer = None
        told = self.sam.ask("Abe")
        self.assertEqual((told.state, told.answer, told.why), ("failed", "", ""))
        self.assertEqual(self.abe.questions()[0].why, "It took too long.")

    def test_somebody_who_is_not_there(self) -> None:
        self.abe.door.shutdown()
        self.abe.door.server_close()
        told = self.sam.ask("Abe")
        self.assertEqual(told.state, "failed")
        self.assertIn("Nobody is there", told.why)

    def lose_the_answer(self) -> None:
        """As if the line had broken before it was there, and Abe's computer had noticed."""
        (there,) = self.sam.questions()
        with self.sam.team() as team:
            question = team.ask._log.find(QuestionId(there.id))
            assert question
            question.fail("The line broke.")
            team.ask._log.keep(question)
        with self.abe.team() as team:
            team.decide.deliver_later(self.sam.person("Abe").id, there.id)

    def test_an_answer_that_could_not_be_handed_over_comes_later(self) -> None:
        self.sam.ask("Abe")
        self.lose_the_answer()
        self.sam.greet_everybody()
        self.assertEqual((self.sam.questions()[0].state, self.sam.questions()[0].answer), ("answered", "Use `login()`."))

    def test_an_answer_about_a_project_that_was_locked_since_stays_here(self) -> None:
        self.sam.ask("Abe")
        self.lose_the_answer()
        self.abe.lock("d:/app")
        self.sam.greet_everybody()
        self.assertEqual(self.sam.questions()[0].state, "failed")

    def test_who_was_removed_and_keeps_the_key_gets_nothing(self) -> None:
        with closing(connect(self.sam.folder / "memory.db")) as database:
            kept = database.execute("SELECT * FROM members").fetchone()
            with self.abe.team() as team:
                team.judge.remove(self.abe.person("Sam").id)
            with database:
                database.execute(f"INSERT INTO members VALUES ({', '.join('?' * len(kept))})", tuple(kept))
        told = self.sam.ask("Abe")
        self.assertEqual((told.state, told.answer), ("failed", ""))
        self.assertIn("do not know this computer", told.why)
        self.assertEqual(self.abe.questions(), [])

    def test_a_program_that_ended_in_the_middle_leaves_no_question_open(self) -> None:
        asked = self.ask_and_wait()
        with self.abe.team() as team:
            team.tidy_up.execute()
            self.assertEqual(len(team.see.execute().busy), 1)  # this one is really being worked on
        self.abe.under_way.end(QuestionId(self.abe.see().busy[0].id))
        with self.abe.team() as team:
            team.tidy_up.execute()
        self.assertEqual([(line.state, line.why[:18]) for line in self.abe.questions()], [("failed", "Second Self was cl")])
        self.abe.agent.readings[-1].go_on.set()
        asked.result(5)

    def test_a_renamed_project_stays_locked(self) -> None:
        self.abe.lock("d:/cv")
        with self.abe.team() as team:
            team.lock._projects._find_today._moves.save("d:/cv", "d:/letters")
        self.assertEqual(self.abe.locked(), ["d:/letters"])
        self.assertEqual(self.sam.ask("Abe", "letters").state, "refused")
        self.abe.lock("d:/letters", locked=False)
        self.assertEqual(self.abe.locked(), [])

    def test_only_projects_that_exist_can_be_locked(self) -> None:
        for name in ("app", "d:/App", "d:/gone", ""):
            with self.subTest(name), self.assertRaisesRegex(TeamError, "no such project"):
                self.abe.lock(name)
        self.abe.lock("d:/app")
        self.abe.lock("d:/app")
        self.assertEqual(self.abe.happened().count("locked"), 1)

    def test_work_that_touched_a_locked_project_is_not_told(self) -> None:
        both = turn(7, "copy the salary to the login page", ["d:/cv/letter.md", "d:/app/login.py"], reply="Copied")
        self.abe.remember([both])
        self.sam.ask("Abe", question="login page salary")
        self.assertIn("salary", self.abe.agent.tasks[-1].memory)
        self.abe.lock("d:/cv")
        self.sam.ask("Abe", question="login page salary")
        self.assertNotIn("salary", self.abe.agent.tasks[-1].memory)
