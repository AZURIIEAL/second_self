from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TieSeen:
    one: str
    other: str
    strength: float
    files: tuple[str, ...]
