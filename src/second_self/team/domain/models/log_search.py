from dataclasses import dataclass

from second_self.team.domain.models.log_part import LogPart


@dataclass(frozen=True, slots=True)
class LogSearch:
    """Which lines of the log are wanted."""

    part: LogPart
    person: str = ""
    words: str = ""
    before: float | None = None
    limit: int = 50
