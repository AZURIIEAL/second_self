from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Commit:
    """Something the developer saved in git, by hand or through an agent."""

    at: float  # when it was written, seconds since 1970
    subject: str
