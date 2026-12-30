from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AgentAtWork:
    """An agent that is running, and the piece of work it is on."""

    session: str
    project: str
    working: bool  # False: it waits for the developer
    since: float  # seconds since 1970
    doing: str
    helpers: tuple[str, ...]
    asked: str  # what the developer asked last, or empty when nothing is known yet
    thread: str | None  # the id of the piece of work
    thread_name: str
