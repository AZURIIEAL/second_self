import re
import unittest
from pathlib import Path
from typing import Final
from xml.etree import ElementTree

from docs.draw import FOLDER, SCENES

ROOT: Final = Path(__file__).resolve().parents[2]
PAGES: Final = ("README.md", "TEAM.md")
AGAIN: Final = "The code changed what this picture shows. Run `python -m docs.draw`."


class DiagramsTest(unittest.TestCase):
    def test_every_picture_shows_what_the_code_does_now(self) -> None:
        for name, scene in SCENES.items():
            with self.subTest(name):
                self.assertTrue((FOLDER / f"{name}.svg").read_text(encoding="utf-8") == scene().svg(), AGAIN)

    def test_a_picture_is_complete_in_itself(self) -> None:
        """GitHub shows no picture that runs a script, and loads nothing for one."""
        for name in SCENES:
            with self.subTest(name):
                svg = (FOLDER / f"{name}.svg").read_text(encoding="utf-8")
                ElementTree.fromstring(svg)
                self.assertNotRegex(svg, r"<script|<image|<foreignObject|@import|\bon\w+=|href=")
                self.assertIn("prefers-reduced-motion", svg)

    def test_every_picture_is_on_a_page_and_every_page_has_its_pictures(self) -> None:
        shown = {
            name for page in PAGES for name in re.findall(r"\(docs/diagrams/([\w-]+)\.svg\)", (ROOT / page).read_text(encoding="utf-8"))
        }
        self.assertEqual(shown, set(SCENES))
        self.assertEqual({file.stem for file in FOLDER.iterdir()}, set(SCENES))
