from dataclasses import dataclass

from second_self.work.domain.models.ids import SessionId


@dataclass(frozen=True, slots=True)
class RunningAgent:
    """An agent that is open on this machine right now."""

    session: SessionId
    folder: str  # where it was started
    working: bool  # False: it waits for the developer
    since: float  # when it began to work, or to wait
    doing: str  # its latest step, in a few words
    helpers: tuple[str, ...]  # what the agents it called in are doing
