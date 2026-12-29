from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Said:
    """Something the developer said, as evidence for a trait."""

    at: float  # seconds since 1970
    quote: str
