import unittest

from second_self.work.infrastructure.claude_code.prompt_cleaner import clean_prompt, opened_files


class PromptCleanerTest(unittest.TestCase):
    def test_editor_noise_is_stripped(self) -> None:
        raw = r"<ide_opened_file>The user opened the file d:\App\a.py in the IDE.</ide_opened_file>go on"
        self.assertEqual(clean_prompt(raw), "go on")
        self.assertEqual(opened_files(raw), ["d:/app/a.py"])

    def test_an_interruption_is_not_a_message(self) -> None:
        self.assertEqual(clean_prompt("[Request interrupted by user]"), "")

    def test_a_slash_command_is_kept_as_typed(self) -> None:
        raw = "<command-name>/review</command-name><command-args>the login</command-args>"
        self.assertEqual(clean_prompt(raw), "/review the login")
