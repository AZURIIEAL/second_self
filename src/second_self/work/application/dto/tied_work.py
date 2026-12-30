from dataclasses import dataclass

from second_self.work.application.dto.shared_file import SharedFile
from second_self.work.application.dto.work_tie import WorkTie


@dataclass(frozen=True, slots=True)
class TiedWork:
    """How all work hangs together."""

    ties: tuple[WorkTie, ...] = ()
    files: tuple[SharedFile, ...] = ()  # those the ties are made of
