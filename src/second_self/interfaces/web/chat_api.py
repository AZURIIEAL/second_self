"""What the page can do with chats.

These may be asked for at any time, also while the memory is busy: following a chat waits until
something happens in it.
"""

from collections.abc import Callable, Mapping

from second_self.conversation.application.conversation_actions import ConversationActions
from second_self.interfaces.arguments import WrongValue, optional_text, required_text
from second_self.interfaces.web.given import Given, whole_number, yes_or_no


class ChatApi:
    def __init__(self, chats: ConversationActions) -> None:
        self._chats = chats
        self.questions: Mapping[str, Callable[[Given], object]] = {
            "chats": lambda given: chats.see.execute(),
            "chat": lambda given: chats.follow.execute(required_text(given, "id"), whole_number(given, "since")),
        }
        self.changes: Mapping[str, Callable[[Given], object]] = {
            "chat/start": lambda given: chats.start.execute(
                required_text(given, "folder"), required_text(given, "mode"), required_text(given, "text")
            ),
            "chat/continue": lambda given: chats.resume.execute(
                required_text(given, "session"), required_text(given, "mode")
            ),
            "chat/say": lambda given: chats.say.execute(required_text(given, "id"), required_text(given, "text")),
            "chat/stop": lambda given: chats.stop.execute(required_text(given, "id")),
            "chat/allow": self._allow,
            "chat/refuse": lambda given: chats.decide.refuse(
                required_text(given, "id"), required_text(given, "request"), optional_text(given, "why") or ""
            ),
            "chat/mode": lambda given: chats.switch.execute(required_text(given, "id"), required_text(given, "mode")),
            "chat/close": lambda given: chats.close.execute(required_text(given, "id")),
        }

    def _allow(self, given: Given) -> object:
        answers = given.get("answers", {})
        if not isinstance(answers, dict) or not all(isinstance(answer, str) for answer in answers.values()):
            raise WrongValue("'answers' has to give a text for every question.")
        self._chats.decide.allow(
            required_text(given, "id"), required_text(given, "request"), answers, yes_or_no(given, "remember")
        )
        return None
