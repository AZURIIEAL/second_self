from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Rhythm:
    """One person's way of leaving work and coming back to it."""

    weights: tuple[float, ...]
    day: int  # turns in a typical working day
    examples: int = 0
