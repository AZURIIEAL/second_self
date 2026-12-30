from dataclasses import dataclass, field

from second_self.work.domain.models.activity import Activity
from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.involvement import EDITED
from second_self.work.domain.models.topic import Topic
from second_self.work.domain.models.turn import Turn
from second_self.work.domain.models.vector import Vector


@dataclass(kw_only=True)
class Thread(Activity):
    """One piece of work. It can run over several sessions, and one session can hold several."""

    id: ThreadId  # the id of the turn that opened it, so it survives a rebuild
    project: str
    topic: Topic = field(default_factory=Topic)

    def add(self, turn: Turn, tick: int, memory: float, *texts: Vector) -> None:
        self.turns.append(turn)
        self.ticks.append(tick)
        self.topic.add(turn.files, texts, memory)

    @property
    def used_files(self) -> dict[str, float]:
        """Every file it read or changed, with the most it ever had to do with it."""
        used: dict[str, float] = {}
        for turn in self.turns:
            for path, involvement in [*turn.files.items(), *((path, EDITED) for path in turn.changed)]:
                used[path] = max(involvement, used.get(path, 0.0))
        return used

    @property
    def own_name(self) -> str:
        """What to call it when you have not named it."""
        # A long opening message describes the work better than "okay" or "/init".
        said = max((turn.text for turn in self.turns[:3]), key=lambda text: min(len(text), 80))
        return " ".join((self.turns[0].title or said).split())
