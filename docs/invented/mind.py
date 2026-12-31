"""How close the invented work is to mind at one moment, as the product itself works it out."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Self

from second_self.work.application.work_picture import WorkPicture
from second_self.work.domain.models.ids import ThreadId
from second_self.work.domain.models.revisit import Revisit
from second_self.work.domain.models.turn import Turn


@dataclass(frozen=True, slots=True)
class Mind:
    heat: dict[str, float]  # by the name of the work
    layer: dict[str, str]
    ids: dict[str, ThreadId]

    @classmethod
    def after(cls, turns: Sequence[Turn], recalled: ThreadId | None = None) -> Self:
        """`recalled` is work that was looked up again after the last message."""
        revisits = [Revisit(recalled, turns[-1].at + 60)] if recalled else []
        picture = WorkPicture(turns, {}, {}, revisits)
        return cls(
            heat={thread.own_name: picture.heat_of(thread) for thread in picture.threads},
            layer={thread.own_name: picture.layer_of(thread).value for thread in picture.threads},
            ids={thread.own_name: thread.id for thread in picture.threads},
        )
