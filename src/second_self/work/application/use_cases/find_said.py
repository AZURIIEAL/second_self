from second_self.work.application.dto.message import Message
from second_self.work.domain.ports.turn_repository import TurnRepository


class FindSaid:
    """The last time the developer said exactly this, or chose it when asked."""

    def __init__(self, turns: TurnRepository) -> None:
        self._turns = turns

    def execute(self, words: str) -> Message | None:
        wanted = _plain(words)
        latest_first = reversed(self._turns.all())
        said = (t for t in latest_first if wanted in _plain(t.text) or any(c.is_quoted_by(words) for c in t.choices))
        turn = next(said, None) if wanted else None
        return Message(turn.id, turn.session, turn.at, turn.text) if turn else None


def _plain(text: str) -> str:
    """Line breaks and capitals do not change what was said."""
    return " ".join(text.lower().split())
