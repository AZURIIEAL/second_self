from dataclasses import dataclass

from second_self.team.domain.models.happening_kind import HappeningKind


@dataclass(frozen=True, slots=True)
class Happening:
    """Something other than a question that belongs in the log."""

    at: float
    kind: HappeningKind
    person: str = ""
    project: str = ""
    detail: str = ""
