import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from second_self.team.infrastructure.throwaway_folders import ThrowawayFolders, is_throwaway


class ThrowawayFoldersTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(os.path.realpath(folder.name))
        elsewhere = patch.object(tempfile, "tempdir", folder.name)
        elsewhere.start()
        self.addCleanup(elsewhere.stop)

    def test_a_folder_is_made_and_cleared_with_all_that_is_in_it(self) -> None:
        made = ThrowawayFolders().make()
        self.assertTrue(is_throwaway(made))
        Path(made, "deep").mkdir()
        locked = Path(made, "deep", "only-read.txt")
        locked.write_text("x", encoding="utf-8")
        locked.chmod(0o444)
        ThrowawayFolders().clear(made)
        self.assertFalse(Path(made).exists())
        ThrowawayFolders().clear(made)  # twice does no harm

    def test_only_what_was_left_behind_is_swept(self) -> None:
        old = ThrowawayFolders().make()
        other = self.folder / "somebody-elses"
        other.mkdir()
        an_hour_later = ThrowawayFolders(clock=lambda: time.time() + 3700)
        ThrowawayFolders().sweep()
        self.assertTrue(Path(old).exists())  # it may be in use
        an_hour_later.sweep()
        self.assertEqual([path.name for path in self.folder.iterdir()], ["somebody-elses"])

    def test_it_is_known_by_its_name(self) -> None:
        for folder, throwaway in {
            r"C:\Temp\second-self-answer-x1": True,
            "/tmp/second-self-answer-x1": True,
            "/tmp/second-self-answer-x1/src": False,
            "d:/projects/second-self": False,
            "": False,
        }.items():
            with self.subTest(folder):
                self.assertEqual(is_throwaway(folder), throwaway)
