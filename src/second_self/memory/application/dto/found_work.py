from dataclasses import dataclass

from second_self.memory.application.dto.excerpt import Excerpt
from second_self.memory.application.dto.work_in_brief import WorkInBrief


@dataclass(frozen=True, slots=True)
class FoundWork:
    """A piece of work that answers a question, with the messages that do so best."""

    work: WorkInBrief
    excerpts: tuple[Excerpt, ...]
    covers: float  # the share of the question it speaks to, 0 to 1
