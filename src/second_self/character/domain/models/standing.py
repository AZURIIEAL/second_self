from enum import StrEnum


class Standing(StrEnum):
    """How far something about the developer can be relied on."""

    NOTICED = "noticed"  # seen, but not often enough to be sure
    EARNED = "earned"  # shown several times, or confirmed by the developer
    REJECTED = "rejected"  # the developer said it is not true
