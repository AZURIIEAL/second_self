from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Choice:
    """A question the developer was asked, with what was offered and what they picked."""

    question: str
    options: tuple[str, ...]
    picked: str  # may be their own words instead of an option

    def is_quoted_by(self, words: str) -> bool:
        """A choice is quoted as "question → picked", where a long question may be cut short."""
        question, arrow, picked = words.rpartition("→")
        asked = _plain(question.rstrip(" …"))
        return bool(arrow and asked) and _plain(self.question).startswith(asked) and _plain(picked) == _plain(self.picked)


def _plain(text: str) -> str:
    return " ".join(text.lower().split())
