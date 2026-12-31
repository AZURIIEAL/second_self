from dataclasses import dataclass

from second_self.team.domain.models.shown_message import ShownMessage
from second_self.team.domain.models.shown_work import ShownWork


@dataclass(frozen=True, slots=True)
class ShownChat:
    """Everything that was said in one piece of their work."""

    work: ShownWork
    messages: tuple[ShownMessage, ...]
