from second_self.conversation.application.errors import ConversationError
from second_self.conversation.domain.models.mode import Mode


def mode_named(name: str) -> Mode:
    try:
        return Mode(name)
    except ValueError:
        raise ConversationError(f"'{name}' is not a mode. Use {', '.join(mode.value for mode in Mode)}.") from None
