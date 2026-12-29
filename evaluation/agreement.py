from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Self

from second_self.work.domain.models.ids import TurnId


@dataclass(frozen=True, slots=True)
class Agreement:
    """B-cubed: for a typical turn, how pure is its thread, and how complete?

    Purity falls when different work is mixed together. Completeness falls when one piece
    of work is split into several.
    """

    pure: float
    complete: float

    @property
    def score(self) -> float:
        return 2 * self.pure * self.complete / (self.pure + self.complete)

    @classmethod
    def between(cls, placed: Mapping[TurnId, str], truth: Mapping[TurnId, str]) -> Self:
        ids = [turn for turn in truth if turn in placed]
        ours: dict[str, set[TurnId]] = defaultdict(set)
        theirs: dict[str, set[TurnId]] = defaultdict(set)
        for turn in ids:
            ours[placed[turn]].add(turn)
            theirs[truth[turn]].add(turn)
        shared = [(ours[placed[turn]], theirs[truth[turn]]) for turn in ids]
        return cls(
            pure=sum(len(mine & real) / len(mine) for mine, real in shared) / len(ids),
            complete=sum(len(mine & real) / len(real) for mine, real in shared) / len(ids),
        )
