from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SharedFile:
    """A file with all the work that read or changed it."""

    path: str
    threads: tuple[str, ...]
