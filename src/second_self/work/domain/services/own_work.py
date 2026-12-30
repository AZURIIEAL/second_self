"""Tell what the developer did alone from what happened while an agent was at work.

Nothing on the disk says who changed a file. But when no agent was working in the project
at that moment, it was the developer.
"""

from collections.abc import Sequence
from typing import Final

from second_self.work.domain.models.turn import Turn
from second_self.work.domain.services.paths import is_within

_SLACK: Final = 120  # seconds: what an agent started can finish just after its last word


def at_work_in(project: str, turns: Sequence[Turn]) -> list[Turn]:
    """The turns in which an agent did something in the project, wherever it was started.

    One that committed anything counts too: agents do several projects at once by going from
    folder to folder, and the history does not say which.
    """
    return [t for t in turns if t.project == project or t.commits or any(is_within(path, project) for path in t.files)]


def done_alone(moment: float, turns_there: Sequence[Turn]) -> bool:
    return not any(turn.at <= moment <= turn.ended + _SLACK for turn in turns_there)
