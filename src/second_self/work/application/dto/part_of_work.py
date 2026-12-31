from dataclasses import dataclass

from second_self.work.application.dto.thread_detail import ThreadDetail
from second_self.work.application.dto.tied_work import TiedWork


@dataclass(frozen=True, slots=True)
class PartOfWork:
    """What was done in some of the projects, as if there were no others."""

    details: tuple[ThreadDetail, ...] = ()  # the latest first
    tied: TiedWork = TiedWork()
