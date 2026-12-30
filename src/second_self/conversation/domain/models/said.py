from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Said:
    """What the developer typed."""

    text: str
