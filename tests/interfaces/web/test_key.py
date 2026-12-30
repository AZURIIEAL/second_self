import tempfile
import unittest
from pathlib import Path

from second_self.interfaces.web.key import fits, keep_key, kept_key, new_key


class KeyTest(unittest.TestCase):
    def test_every_start_has_its_own(self) -> None:
        self.assertNotEqual(new_key(), new_key())
        self.assertGreater(len(new_key()), 30)

    def test_only_the_whole_key_fits(self) -> None:
        self.assertTrue(fits("abc", "abc"))
        for shown in ("", "ab", "abcd", "ABC", "é"):
            with self.subTest(shown):
                self.assertFalse(fits(shown, "abc"))

    def test_it_is_kept_for_the_page_that_runs(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder, "key.json")
            self.assertIsNone(kept_key(file, 1))
            keep_key(file, 1, "old")
            keep_key(file, 2, "new")
            self.assertEqual((kept_key(file, 2), kept_key(file, 1)), ("new", None))
            file.write_text("[broken", encoding="utf-8")
            self.assertIsNone(kept_key(file, 2))


if __name__ == "__main__":
    unittest.main()
