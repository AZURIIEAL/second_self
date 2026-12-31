from collections.abc import Callable
from dataclasses import replace

from second_self.team.application.dto.log_page import LogPage
from second_self.team.application.errors import TeamError
from second_self.team.application.summaries import line_of, visit_line
from second_self.team.domain.models.log_part import LogPart
from second_self.team.domain.models.log_search import LogSearch
from second_self.team.domain.models.visit import Visit
from second_self.team.domain.ports.log import Log


class ReadLog:
    """Everything that was asked, answered, refused, looked at and changed."""

    def __init__(self, log: Log, clock: Callable[[], float]) -> None:
        self._log = log
        self._clock = clock

    def execute(self, part: str = "all", person: str = "", words: str = "", before: float | None = None) -> LogPage:
        if part not in set(LogPart):
            raise TeamError(f"The log has no part called {part}.")
        search = LogSearch(LogPart(part), person, words, before)
        found = self._log.lines(replace(search, limit=search.limit + 1))
        now = self._clock()
        lines = (visit_line(entry, now) if isinstance(entry, Visit) else line_of(entry) for entry in found[: search.limit])
        return LogPage(tuple(lines), len(found) > search.limit)
