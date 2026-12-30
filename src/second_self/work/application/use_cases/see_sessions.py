from typing import Final

from second_self.work.application.dto.session_summary import SessionSummary
from second_self.work.application.errors import NothingRemembered
from second_self.work.application.picture_reader import PictureReader
from second_self.work.domain.models.ids import SessionId
from second_self.work.domain.models.turn import Turn

_NAME: Final = 80  # letters


class SeeSessions:
    """Every conversation with an agent, the latest first."""

    def __init__(self, pictures: PictureReader) -> None:
        self._pictures = pictures

    def execute(self) -> list[SessionSummary]:
        try:
            turns = self._pictures.read().turns
        except NothingRemembered:
            return []
        sessions: dict[SessionId, list[Turn]] = {}
        for turn in turns:
            sessions.setdefault(turn.session, []).append(turn)
        return sorted(map(_summary, sessions.values()), key=lambda session: -session.last_at)


def _summary(turns: list[Turn]) -> SessionSummary:
    title = next((turn.title for turn in turns if turn.title), "") or turns[0].text.strip().partition("\n")[0]
    last = turns[-1]
    return SessionSummary(last.session, title[:_NAME], last.project, last.at, len(turns))
