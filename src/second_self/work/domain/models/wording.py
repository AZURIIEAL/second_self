from dataclasses import dataclass

from second_self.work.domain.models.vector import Vector


@dataclass(frozen=True, slots=True)
class Wording:
    """The words of a turn: what the developer said, and how the agent replied."""

    said: Vector
    reply: Vector
