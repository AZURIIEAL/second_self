import unittest

from second_self.work.infrastructure.claude_code.shell_command import commits, files_named


class ShellCommandTest(unittest.TestCase):
    def test_a_commit_that_was_run_counts(self) -> None:
        for command in (
            "git commit -m x",
            'git add . && git -C "D:/my app" commit -m "fix it"',
            "git commit -m \"$(cat <<'EOF'\nFix the login\nEOF\n)\"",
            "cat > a.txt <<'EOF'\nhello\nEOF\ngit commit -am x",
            "git commit -m @'\nDon't break it\n'@",
            "docker run --entrypoint sh -v 'D:/my app:/app' image -c 'git commit -m x'",
            'docker run --entrypoint sh image -c "cd app && git commit -m \\"fix it\\""',
            "bash <<'EOF'\ngit commit -m x\nEOF",
        ):
            with self.subTest(command):
                self.assertTrue(commits(command))

    def test_a_commit_that_was_only_mentioned_does_not(self) -> None:
        for command in (
            "cat > test.py <<'EOF'\nrun('git commit -m x')\nEOF",
            "cat > run.sh <<'EOF'\ngit commit -m x\nEOF",
            "python - <<E\ngit commit -m x\nE",
            "python -c 'print(\"git commit\")'",
            "grep -rn 'git commit' .",
            'echo "then run git commit"',
            "git log --grep commit",
            "git commit-tree abc",
        ):
            with self.subTest(command):
                self.assertFalse(commits(command))

    def test_files_are_found_from_the_folder_it_ran_in(self) -> None:
        self.assertEqual(list(files_named("cat ./a.py D:\\Lib\\b.py ../c.py notes.zzz", "d:/app")), ["d:/app/a.py", "d:/lib/b.py"])
