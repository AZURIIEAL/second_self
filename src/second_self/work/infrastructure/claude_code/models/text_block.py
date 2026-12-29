from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TextBlock:
    """Something that was written, by the developer or by the agent."""

    text: str
