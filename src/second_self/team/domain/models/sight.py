from dataclasses import dataclass

from second_self.team.domain.models.shown_agent import ShownAgent
from second_self.team.domain.models.shown_map import ShownMap


@dataclass(frozen=True, slots=True)
class Sight:
    """What you see when you look at the work of somebody else."""

    chats: bool  # may what was said be read, too?
    agents: tuple[ShownAgent, ...]
    map: ShownMap | None  # None: it is still the one you know
