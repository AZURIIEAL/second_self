import unittest

from second_self.character.domain.models.evidence import Evidence
from second_self.character.domain.models.standing import Standing
from second_self.character.domain.models.trait import Trait


def said(message: str, session: str) -> Evidence:
    return Evidence(message, session, 0.0, "use the proven one")


class TraitTest(unittest.TestCase):
    def test_it_has_to_be_shown_in_three_sessions(self) -> None:
        trait = Trait("t", "Prefers proven tools")
        for message, session, standing in (
            ("m1", "s1", Standing.NOTICED),
            ("m2", "s1", Standing.NOTICED),
            ("m3", "s1", Standing.NOTICED),
            ("m4", "s2", Standing.NOTICED),
            ("m5", "s3", Standing.EARNED),
        ):
            trait = trait.shown_by(said(message, session))
            self.assertEqual(trait.standing, standing, message)

    def test_one_message_counts_once(self) -> None:
        trait = Trait("t", "Prefers proven tools").shown_by(said("m1", "s1"))
        self.assertEqual(trait.shown_by(said("m1", "s1")), trait)

    def test_the_developer_settles_it(self) -> None:
        trait = Trait("t", "Likes tabs").shown_by(said("m1", "s1"))
        self.assertEqual(trait.confirm().standing, Standing.EARNED)
        self.assertEqual(trait.correct("Likes spaces").standing, Standing.EARNED)
        rejected = trait.confirm().reject()
        self.assertEqual((rejected.standing, rejected.evidence), (Standing.REJECTED, ()))
