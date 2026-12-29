import unittest

from second_self.work.infrastructure.claude_code.shell_command import commits, files_named, files_written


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

    def test_files_written_by_a_command_were_changed(self) -> None:
        for command, written in (
            ("cat > src/a.py <<'E'\nopen('b.py')\nx > c.py\nE", {"d:/app/src/a.py"}),
            ("echo hi >> notes.md && cat other.md", {"d:/app/notes.md"}),
            ("sed -i 's/a/b/' x.py y.py; cat z.py", {"d:/app/x.py", "d:/app/y.py"}),
            ("ls | tee -a log.txt", {"d:/app/log.txt"}),
            ("W=src/work; D=$W/domain\ncat > $D/a.py <<'E'\nE\nsed -i s/a/b/ ${W}/b.py", {"d:/app/src/work/domain/a.py", "d:/app/src/work/b.py"}),
            ("cat > $UNKNOWN/a.py <<'E'\nE", set()),
            ("python a.py > /dev/null 2>&1", set()),
            ("grep -c 'a -> b.py' c.py", set()),
        ):
            with self.subTest(command):
                self.assertEqual(set(files_written(command, "d:/app")), written)

    def test_files_are_found_from_the_folder_it_ran_in(self) -> None:
        self.assertEqual(list(files_named("cat ./a.py D:\\Lib\\b.py ../c.py notes.zzz", "d:/app")), ["d:/app/a.py", "d:/lib/b.py"])
