from enum import Enum


class Mode(Enum):
    """How much the assistant may do without asking."""

    AUTO = "auto"  # it decides what is safe, and asks about the rest
    ASK = "ask"  # it asks before every change
    PLAN = "plan"  # it only reads, and says what it would do
