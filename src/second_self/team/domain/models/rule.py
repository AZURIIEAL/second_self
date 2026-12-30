from enum import StrEnum


class Rule(StrEnum):
    """What the agent does with a question from the group."""

    ITSELF = "itself"  # it answers without the developer
    ASK = "ask"  # it prepares an answer, and the developer sends it
    OFF = "off"  # nobody gets an answer
