import unittest
from dataclasses import replace

from second_self.interfaces.cli.text import current_work_text, thread_line
from second_self.work.application.dto.current_work import CurrentWork
from second_self.work.application.dto.project_summary import ProjectSummary
from second_self.work.application.dto.thread_summary import ThreadSummary

LOGIN = ThreadSummary(
    id="abcdef123", name="Fix the login", project="d:/projects/app", layer="active",
    warmth=0.42, messages=3, last_at=0.0, quiet_for=0, pinned=False, unfinished=True,
)  # fmt: skip


class TextTest(unittest.TestCase):
    def test_a_thread_fits_on_one_line(self) -> None:
        self.assertEqual(thread_line(LOGIN), "  abcdef   42%  app: Fix the login  (3 msg, uncommitted or failing)")
        long = thread_line(replace(LOGIN, name="x" * 100, pinned=True, unfinished=False))
        self.assertIn("x" * 67 + "…  (3 msg, pinned)", long)

    def test_current_work(self) -> None:
        work = CurrentWork(
            current=LOGIN, detour_from=replace(LOGIN, name="Payments"), juggling=(), drifting=(LOGIN,),
            projects=(ProjectSummary("d:/projects/app", 1.0),), active=(LOGIN,), recent=(), archived=7,
        )  # fmt: skip
        self.assertEqual(current_work_text(work).splitlines(), [
            "You are on: Fix the login  [app]",
            "Looks like a detour from: Payments",
            "Drifting away from: Fix the login",
            "", "Projects", "  100%  app",
            "", "Active", thread_line(LOGIN),
            "", "Recent", "  nothing",
            "", "Archive: 7 threads (second-self threads --all)",
        ])  # fmt: skip
