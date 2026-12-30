from dataclasses import dataclass, field

from second_self.team.domain.models.ids import MemberId


@dataclass(frozen=True, slots=True, kw_only=True)
class Introduction:
    """How to reach somebody in the group, told by somebody who knows both."""

    pair: MemberId
    key: bytes = field(repr=False)
    name: str
    computer: str
    address: str
    port: int
