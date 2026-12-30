from dataclasses import dataclass
from typing import Literal, TypeAlias

OpenKind: TypeAlias = Literal["question", "changes", "tests"]


@dataclass(frozen=True, slots=True)
class OpenEnd:
    """Something the developer started and did not finish."""

    kind: OpenKind
    project: str
    at: float  # seconds since 1970
    questions: tuple[str, ...]  # what an agent asked and got no answer to
    about: str  # what it said just before asking
    files: tuple[str, ...]  # changed and not committed, inside the project
    by_hand: tuple[str, ...]  # those of the files that were changed while no agent was at work
    thread: str | None  # the id of the piece of work, if it belongs to one
    message: str | None  # the id to settle a question with
