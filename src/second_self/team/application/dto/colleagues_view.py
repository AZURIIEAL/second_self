from dataclasses import dataclass

from second_self.team.application.dto.log_line import LogLine
from second_self.team.application.dto.person import Person


@dataclass(frozen=True, slots=True)
class ColleaguesView:
    """Who an agent can ask, and what came in since it last looked."""

    group: str
    people: tuple[Person, ...]
    news: tuple[LogLine, ...]
