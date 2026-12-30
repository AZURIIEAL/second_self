import unittest

from second_self.work.infrastructure.redaction import MASK, redact


class RedactionTest(unittest.TestCase):
    def test_secrets_are_removed(self) -> None:
        fake = "Ab3" * 14
        for text in (
            f"use this gsk_{fake}",
            f"sk-ant-{fake}",
            f"Authorization: Bearer {fake}",
            "postgres://admin:hunter2@localhost/db",
            "password = hunter2",
            '"api_key": "hunter2"',
            "**Password:** hunter2",
            "**Password**: hunter2 and more",
            "`api_key` = hunter2",
            "__token__ is **hunter2**",
            "-----BEGIN PRIVATE KEY-----\nhunter2\n-----END PRIVATE KEY-----",
        ):
            with self.subTest(text[:20]):
                clean = redact(text)
                self.assertIn(MASK, clean)
                self.assertNotIn("hunter2", clean)
                self.assertNotIn(fake, clean)

    def test_removing_twice_changes_nothing(self) -> None:
        for text in ("password = hunter2", "**Password:** hunter2", "postgres://admin:hunter2@localhost/db", "Bearer abcdefghijklmnop"):
            self.assertEqual(redact(redact(text)), redact(text))

    def test_ordinary_text_is_kept(self) -> None:
        for text in ("push it to main", "see D:\\projects\\app\\src\\LoginScreen2.tsx", "commit 5f949de9 broke the login",
                     "**Why no passwords:** the developer says that people forget them", "The token is not checked."):  # fmt: skip
            self.assertEqual(redact(text), text)
