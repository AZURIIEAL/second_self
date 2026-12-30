from dataclasses import dataclass

from second_self.memory.application.dto.work_in_brief import WorkInBrief
from second_self.memory.application.dto.work_in_detail import WorkInDetail
from second_self.work.application.dto.open_end import OpenEnd
from second_self.work.application.dto.own_commit import OwnCommit


@dataclass(frozen=True, slots=True)
class Briefing:
    """What an agent should know before it starts."""

    current: WorkInDetail
    active: tuple[WorkInDetail, ...]  # besides the current one, warmest first
    recent: tuple[WorkInBrief, ...]  # warmest first
    here: tuple[WorkInBrief, ...]  # last done in the folder the agent is in, unless already mentioned
    detour_from: str | None  # the name of the main work, if the current one looks like a side trip
    archived: int
    open: tuple[OpenEnd, ...]  # what was left unfinished, in this folder first
    own_commits: tuple[OwnCommit, ...]  # what the developer committed without an agent, the latest first
