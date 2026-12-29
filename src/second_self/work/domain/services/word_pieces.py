"""Cut text into pieces of words, so that "teh diagarms" still resembles "the diagrams"."""

import math
import re
from collections import Counter

from second_self.work.domain.models.turn import Turn
from second_self.work.domain.models.vector import Vector
from second_self.work.domain.models.wording import Wording


def word_pieces(text: str) -> Vector:
    found: Counter[str] = Counter()
    for word in re.findall(r"[a-z0-9]+", text.lower()[:1500]):
        padded = f"^{word}$"
        if len(padded) <= 4:
            found[padded] += 1
        for i in range(len(padded) - 3):
            found[padded[i : i + 4]] += 1
    return {piece: 1 + math.log(count) for piece, count in found.items()}


def wording_of(turn: Turn) -> Wording:
    return Wording(word_pieces(turn.text), word_pieces(turn.reply))
