from dataclasses import dataclass

from second_self.memory.application.dto.excerpt import Excerpt
from second_self.memory.application.dto.work_in_brief import WorkInBrief


@dataclass(frozen=True, slots=True)
class WorkInDetail:
    """A piece of work with what was said and done in it."""

    work: WorkInBrief
    excerpts: tuple[Excerpt, ...]  # in the order they happened
    left_out: int  # messages that had no room
    edited: tuple[str, ...]  # files that were changed, the latest first
