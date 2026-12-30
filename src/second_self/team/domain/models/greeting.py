from dataclasses import dataclass

from second_self.team.domain.models.rule import Rule


@dataclass(frozen=True, slots=True)
class Greeting:
    """What one side tells the other about itself, each time they are in touch."""

    name: str
    computer: str
    port: int
    projects: tuple[str, ...]  # by name, and only the open ones
    rule: Rule
