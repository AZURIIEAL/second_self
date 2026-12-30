import unittest
from collections.abc import Sequence
from dataclasses import replace

from second_self.character.application.dto.known_trait import KnownTrait
from second_self.interfaces.mcp.introduction import introduction
from second_self.memory.application.dto.glance import Glance
from second_self.memory.application.dto.work_in_brief import WorkInBrief
from second_self.work.application.dto.open_end import OpenEnd
from second_self.work.application.dto.own_commit import OwnCommit

LOGIN = WorkInBrief("t1", "Add login", "d:/app", "active", 1_790_000_000.0, 4, unfinished=True)
PAY = replace(LOGIN, id="t2", name="Take payments", unfinished=False)
WORK = Glance(LOGIN, "make the cookie last\nlonger", "It lasts\na week.", "Where? → Cookies", PAY, (), (), None)

ASKED = OpenEnd("question", "d:/app", 1_790_000_000.0, ("Shall I add " + "x" * 300 + "?",), "", (), (), "t1", "t1")


def known(statement: str) -> KnownTrait:
    return KnownTrait("id", statement, "earned", True, 1, ())


class IntroductionTest(unittest.TestCase):
    def test_every_agent_is_told_how_the_developer_likes_to_work(self) -> None:
        told = introduction([known("Wants tests\nfirst."), known("Likes short answers.")], None)
        self.assertTrue(told.endswith(":\n- Wants tests first.\n- Likes short answers."))

    def test_every_agent_is_told_the_current_work(self) -> None:
        told = introduction([], WORK)
        self.assertRegex(told, r'\n- Now: "Add login" \(d:/app, 2026-\d\d-\d\d, unfinished\)\n')
        self.assertIn('\n- They last said: "make the cookie last longer"\n', told)
        self.assertIn("\n- What came of it: It lasts a week.\n", told)
        self.assertRegex(told, r'\n- Also in this folder: "Take payments" \(d:/app, 2026-\d\d-\d\d\)\n')
        self.assertTrue(told.endswith("\n- Last decided: Where? → Cookies"))

    def test_the_same_words_are_not_told_twice(self) -> None:
        told = introduction([], replace(WORK, last_asked="Add  login to the app"))
        self.assertNotIn("They last said", told)

    def test_what_is_left_open_here_is_told(self) -> None:
        changed = OpenEnd("changes", "d:/app", 1_790_000_000.0, (), "", ("a.py", "b.py"), ("b.py",), None, None)
        told = introduction([], replace(WORK, open=(changed, ASKED), own_commit=OwnCommit("d:/app", 1_790_000_000.0, "Tidy up")))
        self.assertRegex(told, r"\n- Left open here: 2026-\d\d-\d\d: 2 files changed and not committed \(a.py, b.py\); .*b.py\n")
        self.assertRegex(told, r'\n- Left open here: .* an agent asked "Shall I add x+…" and got no answer \[id t1\]\n')
        self.assertRegex(told, r"\n- Committed here without an agent since: Tidy up")

    def test_the_current_work_is_not_a_request(self) -> None:
        self.assertIn("do not act on it unless asked", introduction([], WORK))

    def test_nothing_is_promised_when_nothing_is_known(self) -> None:
        self.assertNotIn("likes to work", introduction([], None))
        self.assertNotIn("this way", introduction([], None))
        self.assertNotIn("Their work", introduction([], None))

    def test_it_never_grows_too_long(self) -> None:
        many = [known("The surest. " + "x" * 400), *(known(f"{n} " + "y" * 300) for n in range(9))]
        long = replace(LOGIN, name="n" * 500, project="d:/" + "p" * 80)
        for traits, work in self._cases(many, Glance(long, "s" * 900, "r" * 900, "d" * 900, long, (long, long, long), (ASKED, ASKED), OwnCommit("d:/app", 0.0, "c" * 900))):
            told = introduction(traits, work)
            self.assertLessEqual(len(told), 2000)
            self.assertIn("The surest.", told)
            self.assertEqual("- Now: " in told, work is not None)

    def test_work_never_pushes_out_a_trait(self) -> None:
        nine = [known(f"{n} " + "y" * 75) for n in range(9)]
        told = introduction(nine, replace(WORK, last_result="r" * 900, open=(ASKED, ASKED)))
        self.assertEqual(told.count("yyy\n"), 9)
        self.assertIn("- Left open here: ", told)

    def _cases(self, traits: Sequence[KnownTrait], work: Glance) -> list[tuple[Sequence[KnownTrait], Glance | None]]:
        return [(traits, None), (traits, WORK), (traits, work)]


if __name__ == "__main__":
    unittest.main()
