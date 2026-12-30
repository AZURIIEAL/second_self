from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Asked:
    """A question as it came in from outside."""

    id: str  # in their log
    project: str
    question: str
    branch: str = ""
