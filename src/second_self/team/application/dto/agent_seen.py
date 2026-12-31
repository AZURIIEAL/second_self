from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class AgentSeen:
    """A running agent, for somebody else to see."""

    project: str
    working: bool
    since: float  # seconds since 1970
    work: str | None
    work_name: str
    asked: str = ""  # this and what follows only when chats are shared
    doing: str = ""
    helpers: tuple[str, ...] = ()
