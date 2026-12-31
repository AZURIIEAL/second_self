from dataclasses import dataclass

from second_self.team.application.dto.agent_seen import AgentSeen
from second_self.team.application.dto.map_seen import MapSeen


@dataclass(frozen=True, slots=True)
class SightSeen:
    """The work of one person, as somebody else sees it."""

    chats: bool
    agents: tuple[AgentSeen, ...]
    map: MapSeen | None  # None: it is still the one with the mark that was named
