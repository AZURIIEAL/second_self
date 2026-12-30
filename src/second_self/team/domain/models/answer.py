from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Answer:
    """What the answering agent found out."""

    text: str
    known: bool  # False: it did not find what was asked, and says so
    used: tuple[str, ...]  # ids of the work it relied on
    tokens: int
