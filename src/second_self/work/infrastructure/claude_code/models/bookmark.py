from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Bookmark:
    """How a history file looked when it was last read."""

    path: str
    size: int
    modified: int  # nanoseconds since 1970
    folder: str  # where the session was started
    reading: str  # how it was read; when that changes, the file has to be read again
