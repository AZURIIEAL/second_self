"""Invented turns to test with: some about a login form, some about payments."""

from collections.abc import Sequence
from typing import Final

from second_self.work.domain.models.ids import SessionId, TurnId
from second_self.work.domain.models.turn import Turn

DAY: Final = 86400.0
LOGIN: Final = "fix the login form and the session cookie for users who sign in twice from the same browser"
PAY: Final = (
    "build stripe payments checkout with invoices and refunds plus monthly billing emails"
    " that customers can download later"
)


def turn(
    n: int,
    text: str,
    files: Sequence[str] = (),
    *,
    session: str = "s1",
    at: float | None = None,
    project: str = "d:/app",
    reply: str = "",
    commits: int = 0,
    tests_failing: bool | None = None,
    only_memory: bool = False,
) -> Turn:
    return Turn(
        id=TurnId(f"t{n}"),
        session=SessionId(session),
        at=n * 60.0 if at is None else at,
        project=project,
        branch="main",
        text=text,
        files={path: 1.0 for path in files},
        changed=tuple(files),
        commits=commits,
        tests_failing=tests_failing,
        reply=reply,
        outcome=reply,
        only_memory=only_memory,
    )


def login(
    n: int, *, session: str = "s1", project: str = "d:/app", commits: int = 0, tests_failing: bool | None = None
) -> Turn:
    return turn(
        n, LOGIN, ["d:/app/login.py", "d:/app/session.py"], session=session, project=project,
        reply="Login session cookie fixed", commits=commits, tests_failing=tests_failing,
    )  # fmt: skip


def pay(n: int, *, session: str = "s1", at: float | None = None, tests_failing: bool | None = None) -> Turn:
    return turn(
        n, PAY, ["d:/app/payments.py", "d:/app/stripe.py"], session=session, at=at,
        reply="Stripe checkout added", tests_failing=tests_failing,
    )  # fmt: skip
