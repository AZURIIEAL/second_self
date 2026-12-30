from collections.abc import Sequence
from typing import Protocol

from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.ids import LetterId
from second_self.team.domain.models.invitation import Invitation
from second_self.team.domain.models.meeting import Meeting
from second_self.team.domain.models.member import Member
from second_self.team.domain.models.question import Question
from second_self.team.domain.models.reply import Reply
from second_self.team.domain.models.welcome import Welcome


class Colleagues(Protocol):
    """The computers of the others. Everything here raises `Unreachable` when nobody answers."""

    def join(self, invitation: Invitation, me: Greeting) -> Welcome: ...

    def greet(self, member: Member, me: Greeting) -> Meeting: ...

    def received(self, member: Member, letters: Sequence[LetterId]) -> None: ...

    def ask(self, member: Member, question: Question) -> Reply:
        """Waits for as long as the other side needs."""
        ...

    def part(self, member: Member) -> None:
        """Say goodbye. They cannot be reached after this, and cannot reach us."""
        ...
