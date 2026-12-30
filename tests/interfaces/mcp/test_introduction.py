import unittest

from second_self.character.application.dto.known_trait import KnownTrait
from second_self.interfaces.mcp.introduction import introduction


def known(statement: str) -> KnownTrait:
    return KnownTrait("id", statement, "earned", True, 1, ())


class IntroductionTest(unittest.TestCase):
    def test_every_agent_is_told_how_the_developer_likes_to_work(self) -> None:
        told = introduction([known("Wants tests\nfirst."), known("Likes short answers.")])
        self.assertTrue(told.endswith(":\n- Wants tests first.\n- Likes short answers."))

    def test_nothing_is_promised_when_nothing_is_known(self) -> None:
        self.assertNotIn("likes to work", introduction([]))
        self.assertNotIn("this way", introduction([]))

    def test_it_never_grows_too_long(self) -> None:
        told = introduction([known("The surest. " + "x" * 400), *(known(f"{n} " + "y" * 300) for n in range(9))])
        self.assertLessEqual(len(told), 2000)
        self.assertIn("The surest.", told)


if __name__ == "__main__":
    unittest.main()
