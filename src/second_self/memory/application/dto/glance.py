from dataclasses import dataclass

from second_self.memory.application.dto.work_in_brief import WorkInBrief


@dataclass(frozen=True, slots=True)
class Glance:
    """The current work in a few lines, for an agent that has not asked anything yet."""

    current: WorkInBrief
    last_asked: str
    last_result: str  # empty when nothing has come of it yet
    last_decided: str | None  # as "question → picked", if the developer was asked to choose lately
    here: WorkInBrief | None  # last done in the folder the agent is in, unless that is the current work
    active: tuple[WorkInBrief, ...]  # besides those two, warmest first
