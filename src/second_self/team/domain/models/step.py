from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Step:
    """Something the answering agent does."""

    doing: str
    looked: str = ""  # what it looked at, when it was something to name
