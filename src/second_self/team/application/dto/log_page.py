from dataclasses import dataclass

from second_self.team.application.dto.log_line import LogLine


@dataclass(frozen=True, slots=True)
class LogPage:
    lines: tuple[LogLine, ...]  # the latest first
    more: bool  # there are older ones
