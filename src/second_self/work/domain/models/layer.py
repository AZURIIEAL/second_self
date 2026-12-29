from enum import StrEnum


class Layer(StrEnum):
    """How close a piece of work is kept."""

    ACTIVE = "active"
    RECENT = "recent"
    ARCHIVE = "archive"
