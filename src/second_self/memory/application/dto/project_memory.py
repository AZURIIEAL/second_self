from dataclasses import dataclass

from second_self.memory.application.dto.found_work import FoundWork
from second_self.memory.application.dto.work_in_detail import WorkInDetail


@dataclass(frozen=True, slots=True)
class ProjectMemory:
    """What is remembered about one project, with a question in mind."""

    found: tuple[FoundWork, ...]  # the best answer first
    latest: tuple[WorkInDetail, ...]  # what was done there last, without what was found already
