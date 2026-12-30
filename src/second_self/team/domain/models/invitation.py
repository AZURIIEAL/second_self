from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Invitation:
    """One person may join with this, once, and not for long."""

    address: str
    port: int
    secret: bytes = field(repr=False)
    until: float

    def is_valid(self, now: float) -> bool:
        return now < self.until
