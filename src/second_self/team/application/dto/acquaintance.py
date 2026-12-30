from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True, kw_only=True)
class Acquaintance:
    """How to reach somebody in the group."""

    pair: str
    key: str = field(repr=False)  # hexadecimal
    name: str
    computer: str
    address: str
    port: int
