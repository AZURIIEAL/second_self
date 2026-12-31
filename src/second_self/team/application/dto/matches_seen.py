from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MatchesSeen:
    """In which chats something was said. What was said is read by opening one, and that is written down."""

    works: tuple[str, ...]  # the best first
