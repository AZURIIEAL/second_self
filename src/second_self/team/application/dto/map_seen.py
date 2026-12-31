from dataclasses import dataclass

from second_self.team.application.dto.file_seen import FileSeen
from second_self.team.application.dto.tie_seen import TieSeen
from second_self.team.application.dto.work_seen import WorkSeen


@dataclass(frozen=True, slots=True)
class MapSeen:
    mark: str  # another map has another mark
    works: tuple[WorkSeen, ...]  # the latest first
    ties: tuple[TieSeen, ...]
    files: tuple[FileSeen, ...]
