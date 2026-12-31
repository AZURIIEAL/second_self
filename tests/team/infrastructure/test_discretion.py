import unittest
from pathlib import Path
from unittest.mock import patch

from second_self.team.infrastructure.discretion import discreet

LOCKED = ("d:/work/job-letters", "d:/notes")


def told(text: str) -> str:
    return discreet(text, LOCKED, lambda: ("sam@example.org",))


class DiscretionTest(unittest.TestCase):
    def test_a_locked_folder_is_not_named_however_it_is_written(self) -> None:
        for path in ("d:/work/job-letters/a.md", "D:\\Work\\Job-Letters\\a.md", "/d/work/job-letters", "d:\\\\work\\\\job-letters\\\\x"):
            with self.subTest(path):
                self.assertEqual(told(f"see {path} and go on"), "see [left out] and go on")

    def test_its_name_goes_only_when_it_is_one(self) -> None:
        self.assertEqual(told("Like in Job-Letters, not my-job-lettersets"), "Like in [left out], not my-job-lettersets")
        self.assertEqual(told("take notes about it"), "take notes about it")
        self.assertEqual(told("`d:/notes/x.md`"), "`[left out]`")

    def test_nothing_says_who_and_where_the_developer_is(self) -> None:
        with patch.object(Path, "home", return_value=Path("c:/Users/samsmith")):
            self.assertEqual(told("C:\\Users\\samsmith\\x of sam@example.org"), "~\\x of [left out]")

    def test_everything_else_stays_word_for_word(self) -> None:
        text = "Is 1/2 of /usr/bin fine?\n\n    d:/work/other/a.py\n"
        self.assertEqual(told(text), text)
