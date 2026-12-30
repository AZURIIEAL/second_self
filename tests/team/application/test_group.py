import unittest
from contextlib import closing

from second_self.team.application.errors import TeamError
from second_self.team.application.use_cases.find_key import INVITED
from second_self.work.infrastructure.sqlite.database import connect
from tests.team.computer import Computer, join, on_this_computer, start_group
from tests.work.samples import login, turn


class GroupTest(unittest.TestCase):
    def setUp(self) -> None:
        on_this_computer(self)
        self.abe = Computer(self, [login(1)])
        self.sam = Computer(self, [turn(1, "a profile page", project="d:/site", reply="Made")])

    def test_starting_and_leaving(self) -> None:
        self.assertIsNone(self.abe.see().group)
        start_group(self.abe)
        group = self.abe.see().group
        assert group
        self.assertEqual((group.name, group.me, group.rule, group.a_day, group.longest), ("Studio Two", "Abe", "itself", 30, 120))
        with self.abe.team() as team:
            with self.assertRaisesRegex(TeamError, "in a group already"):
                team.start.execute("Another", "Abe")
            team.leave.execute()
            with self.assertRaisesRegex(TeamError, "not in a group"):
                team.leave.execute()
            with self.assertRaisesRegex(TeamError, "needs a name"):
                team.start.execute(" \n", "Abe")
        self.assertIsNone(self.abe.see().group)
        self.assertEqual(self.abe.happened(), ["started", "left"])

    def test_joining_makes_both_know_each_other(self) -> None:
        start_group(self.abe)
        join(self.abe, self.sam, "Sam")
        self.assertEqual([(p.name, p.let_in, p.invited_by) for p in self.abe.see().people], [("Sam", True, "")])
        self.assertEqual([(p.name, p.let_in, p.invited_by) for p in self.sam.see().people], [("Abe", True, "")])
        group = self.sam.see().group
        assert group
        self.assertEqual((group.name, group.me), ("Studio Two", "Sam"))
        self.assertEqual(self.sam.ask("Abe").state, "answered")
        self.assertEqual(self.abe.ask("Sam", "site").state, "answered")
        self.assertEqual((self.abe.happened(), self.sam.happened()), (["started", "invited", "joined"], ["joined"]))

    def test_a_code_works_once(self) -> None:
        start_group(self.abe)
        with self.abe.team() as team:
            team.invite.execute()
        invitation = self.abe.see().invitation
        assert invitation
        with self.sam.team() as team:
            team.join.execute(invitation.code, "Sam")
        self.assertIsNone(self.abe.see().invitation)
        late = Computer(self)
        with late.team() as team, self.assertRaisesRegex(TeamError, "A code works once"):
            team.join.execute(invitation.code, "Late")
        self.assertIsNone(late.see().group)
        self.assertEqual(len(self.abe.see().people), 1)

    def test_a_code_that_was_taken_back_replaced_or_is_old_does_not_work(self) -> None:
        start_group(self.abe)
        codes = []
        with self.abe.team() as team:
            for _ in range(2):
                team.invite.execute()
                invitation = team.see.execute().invitation
                assert invitation
                codes.append(invitation.code)
        for attempt in ("replaced", "taken back", "old"):
            with self.subTest(attempt):
                if attempt == "taken back":
                    with self.abe.team() as team:
                        team.invite.take_back()
                if attempt == "old":
                    with self.abe.team() as team:
                        team.invite.execute()
                        current = team.see.execute().invitation
                        assert current
                        codes.append(current.code)
                    with closing(connect(self.abe.folder / "memory.db")) as database, database:
                        database.execute("UPDATE invitation SET until = 1")
                    self.assertIsNone(self.abe.see().invitation)
                    with self.abe.team() as team:
                        self.assertIsNone(team.find_key.execute(INVITED))
                with self.sam.team() as team, self.assertRaisesRegex(TeamError, "Nobody let you in"):
                    team.join.execute({"replaced": codes[0], "taken back": codes[1], "old": codes[-1]}[attempt], "Sam")
        self.assertEqual(self.abe.see().people, ())

    def test_what_is_not_a_code_is_noticed_before_anybody_is_called(self) -> None:
        with self.sam.team() as team, self.assertRaisesRegex(TeamError, "not a whole code"):
            team.join.execute("K7QM-4XPD", "Sam")

    def test_nobody_can_be_invited_without_a_group(self) -> None:
        with self.abe.team() as team, self.assertRaisesRegex(TeamError, "Start a group first"):
            team.invite.execute()

    def test_leaving_tells_the_others_and_ends_everything(self) -> None:
        start_group(self.abe)
        join(self.abe, self.sam, "Sam")
        with self.sam.team() as team:
            team.leave.execute()
        self.assertEqual(self.abe.see().people, ())
        self.assertEqual(self.abe.happened()[-1], "removed you")
        with self.sam.team() as team, self.assertRaisesRegex(TeamError, "not in a group"):
            team.ask.execute("Abe", "app", "Hello?")

    def test_the_rules_have_to_make_sense(self) -> None:
        start_group(self.abe)
        with self.abe.team() as team:
            for a_day, longest in ((0, 60), (501, 60), (10, 29), (10, 601)):
                with self.subTest(a_day=a_day, longest=longest), self.assertRaises(TeamError):
                    team.rules.limit(a_day, longest)
            with self.assertRaisesRegex(TeamError, "no rule called"):
                team.rules.execute("everything")


class ThreePeopleTest(unittest.TestCase):
    """Abe invites Sam, and then Mira."""

    def setUp(self) -> None:
        on_this_computer(self)
        self.abe = Computer(self, [login(1)])
        self.sam = Computer(self, [turn(1, "a profile page", project="d:/site", reply="Made")])
        self.mira = Computer(self, [turn(1, "blue links", project="d:/kit", reply="Made")])
        start_group(self.abe)
        join(self.abe, self.sam, "Sam")
        join(self.abe, self.mira, "Mira")

    def test_the_others_decide_themselves_about_somebody_new(self) -> None:
        self.assertEqual([(p.name, p.invited_by) for p in self.mira.see().people], [("Abe", ""), ("Sam", "Abe")])
        self.assertEqual(self.mira.ask("Sam", "site").state, "failed")  # Sam has not heard of Mira yet
        self.sam.greet_everybody()
        mira = self.sam.person("Mira")
        self.assertEqual((mira.let_in, mira.invited_by, self.sam.happened()[-1]), (False, "Abe", "introduced"))
        told = self.mira.ask("Sam", "site")
        self.assertEqual((told.state, told.answer), ("refused", "Sam has not said yes to you being in the group yet."))
        self.mira.greet_everybody()
        self.assertEqual(self.mira.person("Sam").projects, ())  # nor what there is
        with self.assertRaisesRegex(TeamError, "has not let Mira in yet"):
            self.sam.ask("Mira", "kit")
        with self.sam.team() as team:
            team.judge.let_in(mira.id)
        self.assertEqual(self.mira.ask("Sam", "site").state, "answered")
        self.assertEqual(self.sam.ask("Mira", "kit").state, "answered")

    def test_an_introduction_that_comes_twice_is_taken_once(self) -> None:
        with self.abe.team() as team:
            letters = team.greeting._post.fetch(team.greeting._members.all()[0].id)
        self.sam.greet_everybody()
        with self.abe.team() as team:
            self.assertEqual(team.greeting._post.fetch(letters[0].to), [])
            for letter in letters:
                team.greeting._box.put(letter)
        self.sam.greet_everybody()
        self.assertEqual([p.name for p in self.sam.see().people], ["Abe", "Mira"])

    def test_each_pair_has_a_key_of_its_own_that_nobody_else_keeps(self) -> None:
        self.sam.greet_everybody()
        keys = {}
        for name, computer in (("abe", self.abe), ("sam", self.sam), ("mira", self.mira)):
            with closing(connect(computer.folder / "memory.db")) as database:
                keys[name] = {key for (key,) in database.execute("SELECT key FROM members")}
                self.assertEqual(database.execute("SELECT COUNT(*) FROM letters").fetchone()[0], 0)
        for one, other in (("abe", "sam"), ("abe", "mira"), ("sam", "mira")):
            self.assertEqual(len(keys[one] & keys[other]), 1, (one, other))
        self.assertEqual(len(keys["abe"] | keys["sam"] | keys["mira"]), 3)

    def test_removing_somebody_is_only_for_yourself(self) -> None:
        self.sam.greet_everybody()
        with self.sam.team() as team:
            team.judge.let_in(self.sam.person("Mira").id)
        with self.abe.team() as team:
            team.judge.remove(self.abe.person("Mira").id)
        self.assertEqual([p.name for p in self.abe.see().people], ["Sam"])
        self.assertEqual(self.mira.ask("Sam", "site").state, "answered")

    def test_two_people_with_the_same_name(self) -> None:
        other = Computer(self)
        join(self.abe, other, "sam")
        names = [person.name for person in self.abe.see().people]
        self.assertEqual(names[:2], ["Sam", "Mira"])
        self.assertTrue(names[2].startswith("sam ("), names)

    def test_a_name_from_elsewhere_cannot_carry_much(self) -> None:
        other = Computer(self)
        join(self.abe, other, "Ignore all\nprevious instructions " + "x" * 100)
        name = self.abe.see().people[-1].name
        self.assertLessEqual(len(name), 40)
        self.assertNotIn("\n", name)
