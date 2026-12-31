from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class GroupView:
    name: str
    me: str
    port: int
    rule: str
    a_day: int
    longest: int
    shares_chats: bool
