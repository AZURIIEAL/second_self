from dataclasses import dataclass

from second_self.work.application.dto.project_summary import ProjectSummary
from second_self.work.application.dto.thread_summary import ThreadSummary


@dataclass(frozen=True, slots=True)
class CurrentWork:
    """The answer to "what am I working on?"."""

    current: ThreadSummary
    detour_from: ThreadSummary | None
    juggling: tuple[ThreadSummary, ...]
    drifting: tuple[ThreadSummary, ...]
    projects: tuple[ProjectSummary, ...]  # warmest first
    active: tuple[ThreadSummary, ...]  # warmest first
    recent: tuple[ThreadSummary, ...]  # warmest first
    archived: int
