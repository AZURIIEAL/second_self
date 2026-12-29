from second_self.work.application.dto.message import Message
from second_self.work.domain.ports.turn_repository import TurnRepository


class FindSaid:
    """The last time the developer said exactly this."""

    def __init__(self, turns: TurnRepository) -> None:
        self._turns = turns

    def execute(self, words: str) -> Message | None:
        wanted = _plain(words)
        said = (turn for turn in reversed(self._turns.all()) if wanted in _plain(turn.text))
        turn = next(said, None) if wanted else None
        return Message(turn.id, turn.session, turn.at, turn.text) if turn else None


def _plain(text: str) -> str:
    """Line breaks and capitals do not change what was said."""
    return " ".join(text.lower().split())
