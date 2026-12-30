from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Note:
    """Something that happened to the chat itself, such as that it was stopped."""

    text: str
