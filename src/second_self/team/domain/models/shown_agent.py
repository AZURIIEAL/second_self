from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class ShownAgent:
    """An agent of somebody else that is running right now."""

    project: str
    working: bool
    since: float
    work: str | None
    work_name: str
    asked: str = ""  # this and what follows only when they share their chats
    doing: str = ""
    helpers: tuple[str, ...] = ()
