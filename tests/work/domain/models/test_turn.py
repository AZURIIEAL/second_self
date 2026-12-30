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

    def test_what_was_said_just_before_tells_what_it_is_about(self) -> None:
        for outcome, about in (
            ("Done.\n\n**One leftover:** the tag.\n\nShall I remove it?", "One leftover: the tag."),
            ("Done.\n\nI'd test it with one shop first. Do you know one?", "I'd test it with one shop first."),
            ("I need two things:\n- Which date?\n- Is April right?", "I need two things:"),
            ("Shall I?", ""),
            ("1. Shall I?", ""),
            ("Done.", ""),
        ):
            with self.subTest(outcome):
                self.assertEqual(replace(login(1), outcome=outcome).before_asking, about)

    def test_it_ended_when_it_was_last_heard_of(self) -> None:
        self.assertEqual((login(1).ended, replace(login(1), until=90.0).ended), (60.0, 90.0))


if __name__ == "__main__":
    unittest.main()
