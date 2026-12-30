import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from second_self.work.domain.models.commit import Commit
from second_self.work.domain.services.paths import normalise_path
from second_self.work.infrastructure.git.commit_log import GitCommitLog
from second_self.work.infrastructure.git.working_trees import GitWorkingTrees


class GitTest(unittest.TestCase):
    """Real repositories, made for one test and thrown away."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.place = Path(folder.name).resolve()
        self.app = self.place / "app"
        self.app.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "me@example.com")
        self.git("config", "user.name", "Me")
        (self.app / "a.py").write_text("1")
        self.commit("Begin")

    def git(self, *typed: str, at: int | None = None) -> None:
        moment = {"GIT_AUTHOR_DATE": f"{at} +0000", "GIT_COMMITTER_DATE": f"{at} +0000"} if at else {}
        subprocess.run(["git", "-C", str(self.app), *typed], check=True, capture_output=True, env={**os.environ, **moment})

    def commit(self, subject: str, *more: str, at: int | None = None) -> None:
        with (self.app / "log.txt").open("a") as log:
            log.write(subject)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", subject, *more, at=at)

    def test_changed_new_and_deleted_files_are_seen(self) -> None:
        app = normalise_path(str(self.app))
        self.assertTrue(GitWorkingTrees().look([app])[app].is_clean)
        (self.app / "b with space.py").write_text("2")
        (self.app / "a.py").unlink()
        tree = GitWorkingTrees().look([app])[app]
        times = {file.path.removeprefix(app): file.at for file in tree.changed}
        self.assertEqual(set(times), {"/a.py", "/b with space.py"})
        self.assertIsNone(times["/a.py"])
        self.assertAlmostEqual(times["/b with space.py"] or 0, time.time(), delta=60)

    def test_only_the_folder_that_was_asked_about_counts(self) -> None:
        part = self.app / "part"
        part.mkdir()
        (self.app / "b.py").write_text("2")
        self.assertTrue(GitWorkingTrees().look([str(part)])[str(part)].is_clean)

    def test_without_git_there_is_nothing_to_commit_and_a_lost_folder_is_unknown(self) -> None:
        plain, lost = self.place / "plain", self.place / "lost"
        plain.mkdir()
        found = GitWorkingTrees().look([str(plain), str(lost)])
        self.assertEqual({path: tree.is_clean for path, tree in found.items()}, {str(plain): True})

    def test_commits_of_the_developer_since_a_moment(self) -> None:
        self.commit("Long ago", at=1_000_000_000)
        self.commit("Lately, with password = hunter2", at=1_700_000_000)
        self.commit("By somebody else", "--author", "You <you@example.com>", at=1_700_000_001)
        found = GitCommitLog().since({str(self.app): 1_600_000_000, str(self.place / "lost"): 0})
        (made,) = found[str(self.app)]
        self.assertEqual(made.at, 1_700_000_000)
        self.assertNotIn("hunter2", made.subject)
        self.assertEqual(found[str(self.place / "lost")], list[Commit]())


if __name__ == "__main__":
    unittest.main()
