from dataclasses import dataclass

from second_self.conversation.domain.models.option import Option


@dataclass(frozen=True, slots=True)
class Question:
    """Something the assistant wants to know, with the answers it can imagine."""

    text: str
    options: tuple[Option, ...]
    several: bool  # more than one option can be picked
    picked: str = ""
