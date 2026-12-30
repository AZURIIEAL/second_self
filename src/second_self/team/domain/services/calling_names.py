"""Names that came from another computer. They are shown to people and to agents, so they stay short and plain."""

from collections.abc import Collection
from typing import Final

_LONGEST: Final = 40


def plain_name(text: str, longest: int = _LONGEST) -> str:
    return " ".join("".join(letter if letter.isprintable() else " " for letter in text).split())[:longest].strip()


def free_name(name: str, computer: str, taken: Collection[str]) -> str:
    """Nobody may be called like somebody else, or like the developer."""
    used = {other.lower() for other in taken}
    wished = plain_name(name) or plain_name(computer) or "Somebody"
    tries = [wished, f"{wished} ({plain_name(computer)})", *(f"{wished} {number}" for number in range(2, len(used) + 3))]
    return next(name for name in tries if name.lower() not in used)
