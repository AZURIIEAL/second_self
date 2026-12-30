import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from second_self.work.domain.services.paths import normalise_path
from second_self.work.domain.services.secret_files import is_secret_file
from second_self.work.infrastructure.git.committed_code import GitCommittedCode


class GitCommittedCodeTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name, "shop")
        self.into = Path(folder.name, "copy")
        self.into.mkdir()
        self.root.mkdir()
        self.code = GitCommittedCode()
        self.git("init", "-q", "-b", "main")

    def git(self, *command: str) -> str:
        me = ("-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false")
        done = subprocess.run(["git", *me, *command], cwd=self.root, check=True, capture_output=True, encoding="utf-8")
        return done.stdout.strip()

    def write(self, name: str, text: str = "x") -> None:
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def commit(self, *names: str) -> str:
        for name in names:
            self.write(name, f"committed {name}")
        self.git("add", "-A", "-f")
        self.git("commit", "-q", "--allow-empty", "-m", "x")
        return self.git("rev-parse", "HEAD")

    def copied(self, project: str = "", branch: str = "", without: tuple[str, ...] = ()) -> list[str]:
        place = str(self.root / project)
        version = self.code.on_branch(place, branch) if branch else self.code.current(place)
        assert version
        self.assertTrue(self.code.copy(version, str(self.into), without))
        return sorted(file.relative_to(self.into).as_posix() for file in self.into.rglob("*") if file.is_file())

    def test_only_what_is_committed_is_copied(self) -> None:
        head = self.commit("a.py", "src/b.py")
        self.write("a.py", "changed since")
        self.write("new.py")
        self.assertEqual(self.copied(), ["a.py", "src/b.py"])
        self.assertEqual((self.into / "a.py").read_text(encoding="utf-8"), "committed a.py")
        self.assertEqual(str(self.code.current(str(self.root))), f"main at {head[:7]}")
        self.assertEqual((self.root / "a.py").read_text(encoding="utf-8"), "changed since")

    def test_files_made_for_keys_are_left_out_even_when_committed(self) -> None:
        self.commit("a.py", ".env", "deploy/.env.production", ".env.example", "server.pem", "config/secrets.yaml", ".npmrc")
        self.assertEqual(self.copied(), [".env.example", "a.py"])

    def test_another_branch(self) -> None:
        self.commit("a.py")
        self.git("switch", "-q", "-c", "feature/login")
        self.commit("login.py")
        self.git("switch", "-q", "main")
        self.assertEqual(self.copied(), ["a.py"])
        self.assertEqual(self.copied(branch="feature/login"), ["a.py", "login.py"])

    def test_only_branches_can_be_asked_for(self) -> None:
        head = self.commit("a.py")
        self.commit("b.py")
        for name in (head, head[:7], "HEAD", "HEAD~1", "main~1", "main@{1}", "main:a.py", "../main", "-h", "--all", "", "gone"):
            with self.subTest(name):
                self.assertIsNone(self.code.on_branch(str(self.root), name))
        self.assertIsNotNone(self.code.on_branch(str(self.root), "main"))

    def test_a_project_inside_a_repository_is_copied_without_the_rest(self) -> None:
        self.commit("web/page.js", "api/server.py", "README.md")
        self.assertEqual(self.copied("web"), ["page.js"])

    def test_a_locked_project_inside_an_open_one_is_left_out(self) -> None:
        self.commit("a.py", "private/plan.md", "private/deep/x.md", "private-not/y.md")
        self.assertEqual(self.copied(without=(normalise_path(str(self.root / "private")),)), ["a.py", "private-not/y.md"])

    def test_a_link_is_not_followed(self) -> None:
        outside = self.root.parent / "outside.txt"
        outside.write_text("private", encoding="utf-8")
        self.commit("a.py")
        # Git keeps a link as a file with the path in it. This makes one without needing the right to.
        path = self.root.parent / "path"
        path.write_text(str(outside), encoding="utf-8", newline="")
        blob = self.git("hash-object", "-w", str(path))
        self.git("update-index", "--add", "--cacheinfo", f"120000,{blob},link.txt")
        self.git("commit", "-q", "-m", "link")
        self.assertEqual(self.copied(), ["a.py"])

    def test_large_files_are_left_out(self) -> None:
        self.write("film.bin", "x" * 1_000_001)
        self.commit("a.py")
        self.assertEqual(self.copied(), ["a.py"])

    def test_a_folder_without_git_or_without_commits_has_no_code(self) -> None:
        self.assertIsNone(self.code.current(str(self.root)))
        self.assertIsNone(self.code.current(str(self.into)))
        self.assertIsNone(self.code.current(os.path.join(str(self.root), "gone")))
        self.assertIsNone(self.code.on_branch(str(self.into), "main"))


class SecretFilesTest(unittest.TestCase):
    def test_names_that_give_it_away(self) -> None:
        for name in (".env", "a/.env.local", "prod.env", "id_rsa", "id_ed25519.pub", "x/server.KEY", "cert.pem", "aws/credentials.json",
                     "client_secret.json", "secrets.yml", ".pgpass", "terraform.tfstate.backup", "service-account-prod.json"):  # fmt: skip
            with self.subTest(name):
                self.assertTrue(is_secret_file(name))
        for name in ("a.py", ".env.example", "env.py", "keys.py", "secret_santa.py", "passwords.md", "monkey.js", "tokens.css", "src/secrets/reader.py"):
            with self.subTest(name):
                self.assertFalse(is_secret_file(name))


