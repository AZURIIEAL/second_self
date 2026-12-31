import unittest

from second_self.team.domain.models.access import Access
from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.models.invitation import Invitation
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.rule import Rule
from second_self.team.domain.services.calling_names import free_name, plain_name
from second_self.team.domain.services.invitation_code import read_code, write_code
from second_self.team.domain.services.project_names import find_project, names_of


class ProjectNamesTest(unittest.TestCase):
    def test_a_project_is_called_by_its_folder(self) -> None:
        self.assertEqual(names_of(["d:/work/shop", "d:/api"]), {"shop": "d:/work/shop", "api": "d:/api"})

    def test_two_folders_with_the_same_name_are_told_apart(self) -> None:
        names = names_of(["d:/a/app", "d:/b/app", "d:/c/b/app", "d:/web"])
        self.assertEqual(names, {"web": "d:/web", "a/app": "d:/a/app", "d:/b/app": "d:/b/app", "c/b/app": "d:/c/b/app"})
        self.assertEqual(names_of(["d:/app", "d:/app"]), {"app": "d:/app"})

    def test_the_name_of_the_account_is_not_told(self) -> None:
        home = "c:/users/samsmith"
        projects = [home, f"{home}/notes", "d:/notes", f"{home}/cv", f"{home}ers/x"]
        names = names_of(projects, home)
        self.assertEqual(list(names.values()).count(home), 1)
        self.assertEqual(set(names), {"home folder", "home folder/notes", "d:/notes", "cv", "x"})
        self.assertEqual(find_project("Home folder", projects, home), home)

    def test_a_name_is_found_however_it_is_written_but_never_by_a_part(self) -> None:
        projects = ["d:/work/shop-app", "d:/a/api", "d:/b/api"]
        self.assertEqual(find_project(" Shop-App/", projects), "d:/work/shop-app")
        self.assertEqual(find_project("a/api", projects), "d:/a/api")
        for name in ("shop", "app", "api", "", "d:/work/shop-app"):
            with self.subTest(name):
                self.assertIsNone(find_project(name, projects))


class AccessTest(unittest.TestCase):
    def test_everything_is_open_until_it_is_locked(self) -> None:
        self.assertTrue(Access(frozenset()).allows("d:/app"))
        self.assertEqual(Access(frozenset({"d:/cv"})).open_among(["d:/app", "d:/cv"]), ["d:/app"])


class InvitationCodeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.invitation = Invitation("192.168.1.20", 4748, bytes(range(12)), 50.0)
        self.code = write_code(self.invitation)

    def test_it_can_be_read_back(self) -> None:
        self.assertRegex(self.code, r"^([0-9A-HJKMNP-TV-Z]{4}-){7}[0-9A-HJKMNP-TV-Z]{4}$")
        for written in (self.code, self.code.lower(), self.code.replace("-", " "), f"  {self.code}\n", self.code.replace("0", "O")):
            with self.subTest(written):
                self.assertEqual(read_code(written, 50.0), self.invitation)

    def test_every_wrong_letter_is_noticed(self) -> None:
        plain = self.code.replace("-", "")
        for place, letter in enumerate(plain):
            other = "7" if letter != "7" else "8"
            self.assertIsNone(read_code(plain[:place] + other + plain[place + 1 :], 50.0), place)

    def test_letters_that_changed_places_are_noticed(self) -> None:
        plain = self.code.replace("-", "")
        for n in range(len(plain) - 1):
            swapped = plain[:n] + plain[n + 1] + plain[n] + plain[n + 2 :]
            if swapped != plain:
                self.assertIsNone(read_code(swapped, 50.0), n)

    def test_something_else_is_no_code(self) -> None:
        for written in ("", "hello", self.code[:-1], self.code + "A", "U" * 32, "é" * 32):
            with self.subTest(written):
                self.assertIsNone(read_code(written, 50.0))

    def test_the_secret_is_not_shown_by_accident(self) -> None:
        self.assertNotIn(repr(self.invitation.secret), repr(self.invitation))


class NamesTest(unittest.TestCase):
    def test_a_name_from_elsewhere_is_short_and_on_one_line(self) -> None:
        self.assertEqual(plain_name("  Sam\n\tthe\x00 first  "), "Sam the first")
        self.assertEqual(len(plain_name("x" * 500)), 40)

    def test_nobody_can_be_called_like_somebody_else(self) -> None:
        self.assertEqual(free_name("Mira", "PC", ["Sam"]), "Mira")
        self.assertEqual(free_name("sam", "PC", ["Sam"]), "sam (PC)")
        self.assertEqual(free_name("Sam", "PC", ["Sam", "Sam (PC)"]), "Sam 2")
        self.assertEqual(free_name("\n", "", []), "Somebody")


class MemberTest(unittest.TestCase):
    def test_a_greeting_changes_where_somebody_is_but_not_who(self) -> None:
        sam = Member(id=MemberId("m"), name="Sam", computer="A", address="10.0.0.1", port=1, key=b"secret", joined_at=0.0)
        self.assertFalse(sam.is_online(1000.0))
        met = sam.met(Greeting("Mira", "B", 2, ("shop",), Rule.ASK), "10.0.0.2", 1000.0)
        self.assertEqual((met.name, met.computer, met.address, met.port, met.projects), ("Sam", "B", "10.0.0.2", 2, ("shop",)))
        self.assertTrue(met.is_online(1030.0))
        self.assertFalse(met.is_online(1100.0))
        self.assertEqual(met.met(Greeting("Sam", "B", 2, (), Rule.ASK), "", 1.0).address, "10.0.0.2")
        self.assertNotIn("secret", repr(sam))
