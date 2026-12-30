from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Hello:
    """What one side tells the other about itself."""

    name: str
    computer: str
    port: int
    projects: tuple[str, ...]
    rule: str
