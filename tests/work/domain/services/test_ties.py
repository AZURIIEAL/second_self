import unittest
from collections.abc import Sequence
from dataclasses import replace

from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.thread import Thread
from second_self.work.domain.models.tie import Tie
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.ties import tie_together, users_of_files
from tests.work.samples import turn


def work(name: str, *files: str, more: Sequence[Turn] = ()) -> Thread:
    turns = [turn(1, name, [f"d:/app/{file}" for file in files]), *more]
    return Thread(id=ThreadId(name), project="d:/app", turns=turns, ticks=list(range(len(turns))))


def ties(*threads: Thread) -> list[Tie]:
    return tie_together(users_of_files(threads))


def pairs(found: Sequence[Tie]) -> set[tuple[str, str]]:
    return {(tie.one, tie.other) for tie in found}


class TiesTest(unittest.TestCase):
    def test_work_on_the_same_file_belongs_together(self) -> None:
        found = ties(work("cart", "cart.py"), work("checkout", "cart.py", "pay.py"), work("search", "search.py"))
        self.assertEqual(pairs(found), {("cart", "checkout")})
        self.assertEqual(found[0].files, ("d:/app/cart.py",))

    def test_a_rare_file_says_more_than_one_that_everything_uses(self) -> None:
        found = ties(
            work("a", "readme.md", "mail.py"), work("b", "readme.md", "mail.py"), work("c", "readme.md"), work("d", "readme.md")
        )  # fmt: skip
        self.assertEqual((found[0].one, found[0].other), ("a", "b"))
        self.assertEqual(found[0].files, ("d:/app/mail.py", "d:/app/readme.md"))
        self.assertGreater(found[0].strength, found[1].strength)

    def test_changing_a_file_ties_more_than_reading_it(self) -> None:
        reading = replace(turn(1, "read"), files={"d:/app/cart.py": 0.35})
        readers = [Thread(id=ThreadId(name), project="d:/app", turns=[reading], ticks=[0]) for name in ("r1", "r2")]
        found = {tie.one: tie.strength for tie in ties(work("w1", "cart.py"), work("w2", "cart.py"), *readers)}
        self.assertGreater(found[ThreadId("w1")], found[ThreadId("r1")])

    def test_the_most_it_had_to_do_with_a_file_counts(self) -> None:
        looked = replace(turn(2, "look again"), files={"d:/app/cart.py": 0.35})
        self.assertEqual(work("cart", "cart.py", more=[looked]).used_files, {"d:/app/cart.py": 1.0})

    def test_a_name_without_its_folder_ties_nothing(self) -> None:
        loose = [replace(turn(1, name), files={"readme.md": 1.0}, changed=()) for name in ("a", "b")]
        self.assertEqual(ties(*(Thread(id=ThreadId(t.text), project="d:/app", turns=[t], ticks=[0]) for t in loose)), [])

    def test_everything_keeps_its_strongest_ties_and_no_more(self) -> None:
        crowd = [work(f"w{n:02}", "shared.py") for n in range(20)]
        found = ties(*crowd, work("x", "shared.py", "own.py"), work("y", "shared.py", "own.py"))
        self.assertIn(("x", "y"), pairs(found))
        self.assertLess(len(found), 3 * 22 + 1)  # of 231
        self.assertEqual({name for pair in pairs(found) for name in pair}, {*(t.id for t in crowd), "x", "y"})


if __name__ == "__main__":
    unittest.main()
