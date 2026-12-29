import unittest

from second_self.memory.domain.models.memory import Memory
from second_self.memory.domain.services.memory_search import MemorySearch
from second_self.memory.domain.services.shortening import shorten

MEMORIES = [
    Memory("m1", "login", "fix the login form", "The session cookie expired too early. Now it lasts a week.", "", "app login.py"),
    Memory("m2", "login", "and remember me?", "Added a checkbox to the login form.", "", "app login.py"),
    Memory("m3", "pay", "build the stripe checkout", "Chose Stripe over PayPal, because refunds are simpler.", "", "app stripe.py"),
    Memory("m4", "snake", "train the snake longer", "The reward was too small, so it learned nothing.", "", "snake train.py"),
    Memory("m5", "readme", "make the readme shorter", "Half as long now.", "Which tone fits? Warm", "app readme.md"),
]


class MemorySearchTest(unittest.TestCase):
    def setUp(self) -> None:
        self.search = MemorySearch(MEMORIES)

    def threads(self, question: str) -> list[str]:
        return [found.thread for found in self.search.threads(question)]

    def test_it_finds_why_something_was_decided(self) -> None:
        self.assertEqual(self.threads("why did we choose stripe and not paypal?")[0], "pay")

    def test_misspelled_words_still_find_it(self) -> None:
        self.assertEqual(self.threads("strpie chekout")[0], "pay")

    def test_what_was_decided_is_found(self) -> None:
        self.assertEqual(self.threads("which tone did we pick")[0], "readme")

    def test_a_piece_of_work_with_more_answers_comes_first(self) -> None:
        found = self.search.threads("login form")
        self.assertEqual((found[0].thread, len(found[0].matches)), ("login", 2))

    def test_what_was_never_done_is_not_found(self) -> None:
        for question in ("kubernetes certificate renewal", "what was that", ""):
            self.assertEqual(self.threads(question), [])

    def test_it_says_how_much_of_the_question_is_answered(self) -> None:
        whole = self.search.matches("stripe refunds")[0].covers
        part = self.search.matches("stripe refunds kubernetes certificates")[0].covers
        self.assertEqual(whole, 1.0)
        self.assertLess(part, 0.6)

    def test_an_empty_memory_finds_nothing(self) -> None:
        self.assertEqual(MemorySearch([]).threads("login"), [])


class ShorteningTest(unittest.TestCase):
    def test_it_stops_where_a_sentence_ends(self) -> None:
        self.assertEqual(shorten("Short enough.", 50), "Short enough.")
        self.assertEqual(shorten("It was the cookie. It expired far too early.", 30), "It was the cookie. …")
        for room in range(5, 40):
            self.assertLessEqual(len(shorten("word " * 20, room)), room)
