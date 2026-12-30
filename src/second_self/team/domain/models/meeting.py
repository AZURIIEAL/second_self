from dataclasses import dataclass

from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.letter import Letter


@dataclass(frozen=True, slots=True)
class Meeting:
    """What a member said when greeted, and what they had kept for this side."""

    greeting: Greeting
    letters: tuple[Letter, ...]
