from typing import Protocol

from second_self.conversation.domain.models.ids import SessionId
from second_self.conversation.domain.models.past_session import PastSession


class PastSessions(Protocol):
    def find(self, id: SessionId) -> PastSession | None: ...
