from collections.abc import Mapping

from second_self.conversation.application.open_chats import OpenChats
from second_self.conversation.domain.models.ids import RequestId

_NO = "The developer said no. Ask what they would like instead, or go on without it."


class DecideRequest:
    """Answer the assistant when it waits for permission, for a plan to be approved, or for answers."""

    def __init__(self, chats: OpenChats) -> None:
        self._chats = chats

    def allow(self, chat: str, request: str, answers: Mapping[str, str], remember: bool) -> None:
        self._chats.find(chat).allow(RequestId(request), answers, remember)

    def refuse(self, chat: str, request: str, why: str) -> None:
        self._chats.find(chat).refuse(RequestId(request), f"The developer said no: {why}" if why else _NO)
