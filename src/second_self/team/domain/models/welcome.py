from dataclasses import dataclass

from second_self.team.domain.models.introduction import Introduction


@dataclass(frozen=True, slots=True)
class Welcome:
    """What somebody gets who joins: the group, who invited them, and the others."""

    group: str
    host: Introduction
    others: tuple[Introduction, ...]
