from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Told:
    """What the one who asked gets to hear."""

    state: str
    text: str
    looked: tuple[str, ...] = ()
