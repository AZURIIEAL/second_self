from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Answer:
    """What the assistant wrote to the developer."""

    text: str
