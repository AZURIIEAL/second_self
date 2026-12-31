"""An invented developer with a shop and a blog. What the diagrams show is what the real code makes of this."""

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Final, TypeAlias

from second_self.work.domain.models.ids import SessionId, TurnId
from second_self.work.domain.models.turn import Turn

SHOP: Final = "d:/work/shop"
BLOG: Final = "d:/work/blog"

LOGIN: Final = "Log in with a code"
DISCOUNTS: Final = "Discount codes"
DARK: Final = "Dark mode for the blog"

WHY_A_CODE: Final = "why a code and not a magic link"

_Said: TypeAlias = tuple[str, str]  # what the developer asked, and what the agent reported

_LOGIN: Final[Sequence[_Said]] = (
    ("log people in with a code by mail, they always forget the password",
     "Done. The login mails a code of six digits, and checks it."),
    (WHY_A_CODE,
     "A link opens in the browser of the mail app, and the cart is in the other one. With a code people stay where they are."),
    ("let a login code run out after ten minutes", "A login code is now valid for ten minutes."),
    ("and tell them when the code was wrong", "The login page says when a code is wrong or too old."),
    ("test the login with an old code", "Added a test that logs in with an old code. It is refused."),
    ("commit the login", "Committed the login with a code by mail."),
)  # fmt: skip
_DISCOUNTS: Final[Sequence[_Said]] = (
    ("now do discount codes at the checkout, one use per person",
     "Discount codes work at the checkout, once for each person."),
    ("show the discount under the total at the checkout", "The checkout shows the discount under the total."),
    ("a discount code should have a last day", "Each discount code has a last day now."),
    ("what if the discount is more than the total", "Then the total is zero, never less."),
    ("add a list of discount codes for me", "There is a page with every discount code and how often it was used."),
    ("test the checkout with a discount that is over", "Added a test with a discount code that is over."),
    ("commit the discount codes", "Committed the discount codes."),
)  # fmt: skip
_DARK: Final[Sequence[_Said]] = (
    ("the blog needs a dark mode with a switch at the top",
     "The blog has a dark mode now, with a switch at the top of each page."),
    ("the dark mode is too black, make it a soft grey", "The dark mode uses a soft grey."),
    ("code blocks are hard to read in dark mode", "Code blocks have their own dark colours."),
    ("remember the switch for the next visit", "The blog remembers the dark mode switch."),
    ("it flashes white before the dark mode comes", "The dark mode is set before the page is drawn, so nothing flashes."),
    ("also the pictures, make them a bit darker", "Pictures are a little darker in dark mode."),
    ("the switch is too small on a phone", "The dark mode switch is larger on a phone."),
    ("commit the dark mode", "Committed the dark mode of the blog."),
)  # fmt: skip
_TOTALS: Final[Sequence[_Said]] = (
    ("the total is wrong when somebody uses two discount codes",
     "The second discount was taken from the first total. I fixed the order, and one test of the checkout still fails."),
    ("round the discount to whole cents", "The discount is rounded to whole cents at the checkout."),
    ("and show both discount codes on the bill", "The bill lists both discount codes."),
    ("why does the test of the checkout fail", "It expects the old total. The discount is right, the test is not."),
    ("only one of the two discount codes can be in percent", "The checkout takes one discount code in percent at most."),
    ("run the tests of the checkout again", "One test of the checkout still fails: two discount codes, one of them over."),
)  # fmt: skip

_FILES: Final = {
    LOGIN: (f"{SHOP}/src/login.py", f"{SHOP}/src/mail.py"),
    DISCOUNTS: (f"{SHOP}/src/discount.py", f"{SHOP}/src/checkout.py"),
    DARK: (f"{BLOG}/theme.css", f"{BLOG}/switch.js"),
}
_DAY: Final = 86400
# Noon, so that a day is one day in every time zone.
_MONDAY: Final = datetime(2026, 11, 2, 12, tzinfo=UTC).timestamp()

MONDAY: Final = 0
TUESDAY: Final = 1
WEDNESDAY: Final = 2
AFTER_A_BREAK: Final = 16  # two weeks without a single message, and then one more day


def history(until: int = AFTER_A_BREAK) -> list[Turn]:
    """Everything said up to and including that day."""
    days = ((MONDAY, LOGIN, _LOGIN), (TUESDAY, DISCOUNTS, _DISCOUNTS), (WEDNESDAY, DARK, _DARK), (AFTER_A_BREAK, DISCOUNTS, _TOTALS))
    return [turn for day, work, said in days if day <= until for turn in _session(day, work, said)]


def turn(name: str, session: str, at: float, project: str, asked: str, told: str, files: Sequence[str] = (), title: str = "",
         commits: int = 0, failing: bool | None = None) -> Turn:  # fmt: skip
    return Turn(
        id=TurnId(name), session=SessionId(session), at=at, project=project, branch="main", text=asked,
        files={file: 1.0 for file in files}, commits=commits, tests_failing=failing, reply=told, title=title, outcome=told,
        changed=tuple(files),
    )  # fmt: skip


def _session(day: int, work: str, said: Sequence[_Said]) -> list[Turn]:
    begins = _MONDAY + day * _DAY
    project = BLOG if work == DARK else SHOP
    return [
        turn(
            f"d{day}m{number}", f"s{day}", begins + number * 120, project, asked, told, _FILES[work],
            title=work if number == 0 else "",
            commits=int(asked.startswith("commit")),
            failing=True if "still fails" in told else None,
        )
        for number, (asked, told) in enumerate(said)
    ]  # fmt: skip
