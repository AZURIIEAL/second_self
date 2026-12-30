from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class LogLine:
    """One line of the log: a question, or something else that happened."""

    id: str  # empty for what is not a question
    at: float  # seconds since 1970
    kind: str  # "question", or what happened, such as "locked"
    direction: str = ""  # "in" when they asked, "out" when you did
    person: str = ""
    project: str = ""
    branch: str = ""
    question: str = ""
    state: str = ""
    doing: str = ""
    looked: tuple[str, ...] = ()
    answer: str = ""
    why: str = ""
    seconds: float = 0.0
    tokens: int = 0
    held: int = 0
    thread: str | None = None
    by_hand: bool = False
    correction: str = ""
    detail: str = ""
