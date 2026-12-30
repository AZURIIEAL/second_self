from enum import StrEnum


class Direction(StrEnum):
    IN = "in"  # their agent asked yours
    OUT = "out"  # your agent asked theirs
