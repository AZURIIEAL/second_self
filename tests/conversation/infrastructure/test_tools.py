import unittest

from second_self.conversation.infrastructure.claude_code.tools import describe, diff_of, output_of


class ToolsTest(unittest.TestCase):
    def test_every_step_has_a_plain_title(self) -> None:
        for name, given, expected in (
            ("Read", {"file_path": "/home/me/shop/tea.py"}, ("Read tea.py", "/home/me/shop/tea.py")),
            ("Bash", {"command": "ls", "description": "List files"}, ("List files", "ls")),
            ("PowerShell", {"command": "ls"}, ("Run a command", "ls")),
            ("Grep", {"pattern": "tea", "path": "src"}, ("Search for tea", "src")),
            ("Agent", {"description": "Find tea", "prompt": "Go"}, ("Helper: Find tea", "Go")),
            ("mcp__second-self__current_work", {}, ("Ask second-self: current work", "")),
            ("Brew", {"cups": 2}, ("Brew", "cups: 2")),
        ):
            with self.subTest(name):
                self.assertEqual(describe(name, given), expected)

    def test_a_long_change_is_cut_but_counted(self) -> None:
        diff = diff_of("Write", {"file_path": "a", "content": "x\n" * 1000})
        assert diff is not None
        self.assertEqual((diff.added, diff.removed, len(diff.lines), diff.lines[-1]), (1000, 0, 401, " … 600 more lines"))

    def test_changes_far_apart_are_shown_apart(self) -> None:
        old = [str(n) for n in range(30)]
        new = ["first", *old[1:-1], "last"]
        diff = diff_of("Edit", {"old_string": "\n".join(old), "new_string": "\n".join(new)})
        assert diff is not None
        self.assertEqual((diff.added, diff.removed, diff.lines[0], diff.lines.count(" …")), (2, 2, "-0", 1))
        self.assertEqual(diff_of("Edit", {"old_string": "a", "new_string": "a"}), type(diff)((), 0, 0))
        self.assertIsNone(diff_of("Read", {"file_path": "a"}))

    def test_long_output_keeps_its_start_and_end(self) -> None:
        output = output_of({"content": "start" + "x" * 50000 + "end"})
        self.assertLess(len(output), 6100)
        self.assertTrue(output.startswith("start") and output.endswith("end"))


if __name__ == "__main__":
    unittest.main()
