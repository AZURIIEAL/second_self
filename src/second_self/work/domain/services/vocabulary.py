import math
from collections import Counter

from second_self.work.domain.models.vector import Vector
from second_self.work.domain.models.wording import Wording


class Vocabulary:
    """How common each piece of a word is in everything said so far."""

    def __init__(self) -> None:
        self._turns = 0
        self._seen: Counter[str] = Counter()

    def learn(self, wording: Wording) -> None:
        self._turns += 1
        self._seen.update(wording.said.keys() | wording.reply.keys())

    def weigh(self, pieces: Vector) -> Vector:
        """Rare pieces say more about the topic than common ones."""
        weighed = {
            piece: strength * (math.log((1 + self._turns) / (1 + self._seen[piece])) + 0.1)
            for piece, strength in pieces.items()
        }
        size = math.sqrt(sum(strength * strength for strength in weighed.values()))
        return {piece: strength / size for piece, strength in weighed.items()} if size else {}
