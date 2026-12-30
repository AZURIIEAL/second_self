from dataclasses import dataclass

from second_self.memory.application.dto.found_work import FoundWork
from second_self.memory.application.dto.work_in_brief import WorkInBrief


@dataclass(frozen=True, slots=True)
class ProjectMemory:
    """What is remembered about one project, with a question in mind."""

    found: tuple[FoundWork, ...]  # the best answer first
    latest: tuple[WorkInBrief, ...]  # what was done there last, whether it answers the question or not
