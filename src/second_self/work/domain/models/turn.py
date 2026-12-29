from collections.abc import Mapping
from dataclasses import dataclass, field

from second_self.work.domain.models.ids import SessionId, TurnId
from second_self.work.domain.models.involvement import EDITED


@dataclass(frozen=True, slots=True)
class Turn:
    """One thing the developer asked for, together with what happened because of it."""

    id: TurnId
    session: SessionId
    at: float
    project: str
    branch: str
    text: str
    files: Mapping[str, float] = field(default_factory=dict)  # path -> involvement
    commits: int = 0
    merged: bool = False
    tests_failing: bool | None = None  # None: no tests were run
    reply: str = ""  # how the agent described the work; used to tell topics apart, never to learn about you
    title: str = ""  # the session's title, on its first turn only
    outcome: str = ""  # what the agent reported at the end, which is what there is to remember
    only_memory: bool = False  # the agent did nothing but ask this memory

    @property
    def edited(self) -> bool:
        return any(involvement >= EDITED for involvement in self.files.values())

    @property
    def saved(self) -> bool:
        return self.commits > 0 or self.merged

    @property
    def is_work(self) -> bool:
        """Asking what you were working on is not work, and neither is a message nobody answered yet."""
        return (bool(self.reply) or self.edited) and not self.only_memory
