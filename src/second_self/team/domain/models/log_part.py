from enum import StrEnum


class LogPart(StrEnum):
    ALL = "all"
    IN = "in"  # what they asked
    OUT = "out"  # what you asked
    NEEDS = "needs"  # what waits for the developer
