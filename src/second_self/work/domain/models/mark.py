from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Mark:
    """What the developer said about a thread. It always wins over what was worked out."""

    name: str | None = None
    pinned: bool = False
    done_at: float | None = None
