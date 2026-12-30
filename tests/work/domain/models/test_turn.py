import unittest
from dataclasses import replace

from tests.work.samples import login


class TurnTest(unittest.TestCase):
    def asked(self, outcome: str) -> tuple[str, ...]:
        return replace(login(1), outcome=outcome).questions

    def test_only_what_is_asked_at_the_very_end_waits_for_an_answer(self) -> None:
        self.assertEqual(self.asked("Is this fine? Yes.\n\nIt works. **Shall I commit it?**\n"), ("Shall I commit it?",))
        self.assertEqual(self.asked("Why did it fail? The cookie expired."), ())
        self.assertEqual(self.asked("Shall I go on?\n\nI did it anyway."), ())
        self.assertEqual(self.asked(""), ())

    def test_a_list_of_questions_is_kept_whole(self) -> None:
        told = "I need three things:\n1. **The date:** which one? I found two.\n2. The letter is there.\n3. Is April right?"
        self.assertEqual(self.asked(told), ("The date: which one? I found two.", "Is April right?"))

    def test_it_ended_when_it_was_last_heard_of(self) -> None:
        self.assertEqual((login(1).ended, replace(login(1), until=90.0).ended), (60.0, 90.0))


if __name__ == "__main__":
    unittest.main()
