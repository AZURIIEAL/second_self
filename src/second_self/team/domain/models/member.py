from dataclasses import dataclass, field, replace
from typing import Final

from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.ids import MemberId
from second_self.team.domain.models.rule import Rule

_GONE: Final = 65.0  # seconds without a sign: they are in touch about three times a minute


@dataclass(frozen=True, slots=True, kw_only=True)
class Member:
    """Somebody else in the group, as this computer knows them."""

    id: MemberId
    name: str
    computer: str
    address: str
    port: int
    key: bytes = field(repr=False)
    joined_at: float
    seen_at: float = 0.0
    let_in: bool = True  # False: somebody else invited them, and the developer has not said yes
    invited_by: str = ""  # empty when it was the developer
    projects: tuple[str, ...] = ()
    rule: Rule = Rule.ITSELF

    def is_online(self, now: float) -> bool:
        return now - self.seen_at < _GONE

    def met(self, greeting: Greeting, address: str, now: float) -> "Member":
        """Names stay as they are, or somebody could take the name of another one. Addresses change."""
        return replace(
            self,
            computer=greeting.computer,
            address=address or self.address,
            port=greeting.port,
            projects=greeting.projects,
            rule=greeting.rule,
            seen_at=now,
        )
