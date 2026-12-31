from dataclasses import dataclass

from second_self.team.domain.models.rule import Rule


@dataclass(frozen=True, slots=True, kw_only=True)
class Group:
    """People who may ask each other's agents. There is no centre: each side decides for itself."""

    name: str
    me: str  # what the others call the developer
    port: int  # where this computer listens to the others
    rule: Rule = Rule.ITSELF
    a_day: int = 30  # questions of one person that are answered in a day
    longest: int = 120  # seconds for one answer
    shares_chats: bool = False  # may they read what was said, and not only see what there is?
